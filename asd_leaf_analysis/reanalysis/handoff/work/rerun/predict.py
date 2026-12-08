"""Apply a saved leaf model (re-analysis 2025-26) to a table of leaf features.

Usage:
    python predict.py MODEL_FILE FEATURES.csv [OUT.csv]

MODEL_FILE   models/ml_<task>_<model>.joblib  (SVM, RF, k-NN, PLS)
             models/nn_<task>_<model>.pt      (DNN-F1, DT-EDNet, EfficientNet-B0, ResNet18, ConvNeXt V2-Atto)
FEATURES.csv one row per leaf; must contain every column named in the model file's "features"
             (raw values, the same units as the feature table of the workbook: first-derivative bands,
             spectral indices, continuum-removal parameters). Other columns are copied to the output.

Tasks: A = healthy (0) vs diseased (1); B = grade 0, 1, 3, 5, 7, 9.
Requires: numpy, pandas, scikit-learn, joblib; for .pt files also torch and timm.
"""
import sys, math, numpy as np, pandas as pd

GRADES = [0, 1, 3, 5, 7, 9]


# ----------------------------------------------------------------------------- networks (same code as training)
def _net(name, K, k, p):
    import torch, torch.nn as nn

    class SE(nn.Module):
        def __init__(s, c, r=8):
            super().__init__(); s.f = nn.Sequential(nn.Linear(c, c // r), nn.ReLU(), nn.Linear(c // r, c), nn.Sigmoid())
        def forward(s, x): return x * s.f(x.mean((2, 3)))[:, :, None, None]

    class CBAM(nn.Module):
        def __init__(s, c, r=8):
            super().__init__(); s.mlp = nn.Sequential(nn.Linear(c, c // r), nn.ReLU(), nn.Linear(c // r, c)); s.sp = nn.Conv2d(2, 1, 3, padding=1)
        def forward(s, x):
            a = torch.sigmoid(s.mlp(x.mean((2, 3))) + s.mlp(x.amax((2, 3))))[:, :, None, None]; x = x * a
            m = torch.cat([x.mean(1, keepdim=True), x.amax(1, keepdim=True)], 1); return x * torch.sigmoid(s.sp(m))

    class KTB(nn.Module):
        def __init__(s, c):
            super().__init__(); s.c = nn.Sequential(nn.Conv2d(c, c, 3, padding=1), nn.BatchNorm2d(c), nn.GELU()); s.cb = CBAM(c)
        def forward(s, x): return x + s.cb(s.c(x))

    class DTEDNet(nn.Module):  # Ma et al. (2026): convolutional embedding, SE, 1 KTB + 4 transformer blocks, class token
        def __init__(s, K, d=128, h=4, drop=0.03):
            super().__init__(); s.emb = nn.Conv2d(1, d, 3, padding=1); s.se = SE(d); s.ktb = KTB(d)
            s.cls = nn.Parameter(torch.zeros(1, 1, d)); s.pos = nn.Parameter(torch.zeros(1, k * k + 1, d))
            L = nn.TransformerEncoderLayer(d, h, 2 * d, drop, activation='gelu', batch_first=True, norm_first=True)
            s.ttb = nn.TransformerEncoder(L, 4, enable_nested_tensor=False); s.ln = nn.LayerNorm(d); s.head = nn.Linear(d, K)
        def forward(s, x):
            x = s.ktb(s.se(s.emb(x))); t = x.flatten(2).transpose(1, 2); t = torch.cat([s.cls.expand(len(t), -1, -1), t], 1) + s.pos
            return s.head(s.ln(s.ttb(t)[:, 0]))

    if name == 'DNN-F1':
        return nn.Sequential(nn.Linear(p, 64), nn.BatchNorm1d(64), nn.ReLU(), nn.Dropout(0.3),
                             nn.Linear(64, 32), nn.BatchNorm1d(32), nn.ReLU(), nn.Dropout(0.3), nn.Linear(32, K))
    if name == 'DT-EDNet':
        return DTEDNet(K)
    import timm
    tm = {'EfficientNet-B0': 'efficientnet_b0', 'ResNet18': 'resnet18', 'ConvNeXt V2-Atto': 'convnextv2_atto'}[name]
    return timm.create_model(tm, pretrained=False, in_chans=1, num_classes=K)


def _predict_net(path, X):
    import torch, torch.nn.functional as Fn
    m = torch.load(path, map_location='cpu', weights_only=False)
    p = len(m['features']); k = m['k']; K = m['n_out']; name = m['model']
    net = _net(name, K, k, p); net.load_state_dict(m['state_dict']); net.eval()
    Z = ((X - m['mean']) / m['sd']).astype(np.float32)          # z-score with the constants of the 1045 fitting leaves
    if name == 'DNN-F1':
        t = torch.tensor(Z)
    else:                                                        # k x k pseudo-image, empty cells 0
        img = np.zeros((len(Z), k * k), np.float32); img[:, :p] = Z; t = torch.tensor(img.reshape(-1, 1, k, k))
        if name in ('EfficientNet-B0', 'ResNet18', 'ConvNeXt V2-Atto'):
            t = Fn.interpolate(t, size=(32, 32), mode='nearest')  # DEV-6: enlarged to 32 x 32
    with torch.no_grad():
        o = torch.cat([net(t[i:i + 256]) for i in range(0, len(t), 256)])
    if m['task'] == 'C':
        return m['task'], o.squeeze(1).numpy().astype(float), None
    pr = torch.softmax(o, 1).numpy()
    return m['task'], pr.argmax(1), pr


def _predict_ml(path, X):
    import joblib
    m = joblib.load(path)
    Xs = m['scaler'].transform(X) if m['scaler'] is not None else X
    est = m['estimator']
    if m['pls_da']:
        out = est.predict(Xs); return m['task'], out.argmax(1), None
    p = np.ravel(est.predict(Xs))
    pr = est.predict_proba(Xs) if hasattr(est, 'predict_proba') and m['task'] != 'C' and getattr(est, 'probability', True) else None
    return m['task'], (p.astype(float) if m['task'] == 'C' else p.astype(int)), pr


def features_of(path):
    if path.endswith('.pt'):
        import torch; return list(torch.load(path, map_location='cpu', weights_only=False)['features'])
    import joblib; return list(joblib.load(path)['features'])


def predict(path, df, clip=True):
    """Returns (task, raw prediction, probabilities or None, DataFrame of readable outputs)."""
    cols = features_of(path)
    miss = [c for c in cols if c not in df.columns]
    if miss:
        raise SystemExit(f'missing feature columns: {miss}')
    X = df[cols].values.astype(float)
    task, p, pr = (_predict_net if path.endswith('.pt') else _predict_ml)(path, X)
    out = pd.DataFrame(index=df.index)
    if task == 'A':
        out['pred_class'] = p; out['pred_label'] = np.where(p == 1, 'diseased', 'healthy')
        if pr is not None: out['prob_diseased'] = pr[:, 1]
    elif task == 'B':
        out['pred_class'] = p; out['pred_grade'] = [GRADES[i] for i in p]
    else:
        out['pred_grade_value'] = np.clip(p, 0, 9) if clip else p
    return task, p, pr, out


if __name__ == '__main__':
    if len(sys.argv) < 3:
        print(__doc__); sys.exit(1)
    model, csv = sys.argv[1], sys.argv[2]
    df = pd.read_csv(csv)
    task, _, _, out = predict(model, df)
    res = pd.concat([df, out], axis=1)
    dst = sys.argv[3] if len(sys.argv) > 3 else csv.rsplit('.', 1)[0] + '_pred.csv'
    res.to_csv(dst, index=False)
    print(f'task {task}: {len(res)} leaves predicted -> {dst}')
