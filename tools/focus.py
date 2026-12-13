from common import *
with sync_playwright() as pw:
 b=pw.chromium.launch(channel='chrome',args=['--enable-gpu','--use-angle=d3d11'])
 c=b.new_context(offline=True);p=c.new_page()
 p.evaluate("()=>{window.log=[];for(let k of ['blur','visibilitychange','focus'])window.addEventListener(k,()=>log.push([k,document.hasFocus(),document.hidden]))}")
 s=c.new_cdp_session(p);s.send('Emulation.setFocusEmulationEnabled',dict(enabled=False))
 print(p.evaluate('[document.hasFocus(),document.hidden]'))
 other=c.new_page();other.bring_to_front();p.wait_for_timeout(330);print(p.evaluate('[log,document.hasFocus(),document.hidden]'))
 p.bring_to_front();p.wait_for_timeout(450);print(p.evaluate('[log,document.hasFocus(),document.hidden]'))
 s.send('Page.setWebLifecycleState',dict(state='frozen'));other.wait_for_timeout(230);s.send('Page.setWebLifecycleState',dict(state='active'));p.wait_for_timeout(200);print(p.evaluate('[log,document.hasFocus(),document.hidden]'))
 b.close()
