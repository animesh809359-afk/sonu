import sys, time, subprocess, os
sys.path.insert(0, '/root/.claude/skills/synced/4f45d97b-0a27-4cd4-81ca-4f53ae4b645e_3447a982-a016-432c-b6ed-4390ec73d1e4/docx/scripts')
from office.soffice import get_soffice_env
import uno
from com.sun.star.beans import PropertyValue
src, pdf, docx_out = [os.path.abspath(a) for a in sys.argv[1:4]]
prof = '/tmp/claude-0/s/456182216175/scratchpad/upd/lo/profile'
p = subprocess.Popen(['soffice', f'-env:UserInstallation=file://{prof}', '--headless', '--invisible', '--norestore',
                      '--accept=socket,host=127.0.0.1,port=2083;urp;'], env=get_soffice_env(),
                     stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
ctx = None
local = uno.getComponentContext()
resolver = local.ServiceManager.createInstanceWithContext('com.sun.star.bridge.UnoUrlResolver', local)
for _ in range(60):
    try:
        ctx = resolver.resolve('uno:socket,host=127.0.0.1,port=2083;urp;StarOffice.ComponentContext'); break
    except Exception:
        time.sleep(1)
smgr = ctx.ServiceManager
desktop = smgr.createInstanceWithContext('com.sun.star.frame.Desktop', ctx)
def pv(n, v):
    x = PropertyValue(); x.Name = n; x.Value = v; return x
doc = desktop.loadComponentFromURL(uno.systemPathToFileUrl(src), '_blank', 0, (pv('Hidden', True),))
idx = doc.getDocumentIndexes()
print('indexes:', idx.getCount())
for i in range(idx.getCount()):
    idx.getByIndex(i).update()
doc.refresh() if hasattr(doc, 'refresh') else None
# second pass so page numbers settle after the TOC length changes
for i in range(idx.getCount()):
    idx.getByIndex(i).update()
doc.storeToURL(uno.systemPathToFileUrl(pdf), (pv('FilterName', 'writer_pdf_Export'),))
doc.storeToURL(uno.systemPathToFileUrl(docx_out), (pv('FilterName', 'MS Word 2007 XML'),))
doc.close(True)
try:
    desktop.terminate()
except Exception:
    pass
p.wait(timeout=60)
print('done')
