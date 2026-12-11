import sys,pathlib
from playwright.sync_api import sync_playwright
engine,root=sys.argv[1:]
files=list(pathlib.Path(root).rglob('pdf-ui.js'))
assert len(files)==1
with sync_playwright() as p:
    browser=getattr(p,engine).launch()
    for mode in ['clear','input','pagehide','pageshow','timeout']:
        page=browser.new_page(accept_downloads=True)
        page.set_content('<body>'+''.join('<input id="'+i+'">' for i in ['fullName','professionalTitle','contact','summary','experience','education','skills','resume','job','locale','documentLanguage','pdf-template','pdf-format'])+''.join('<button id="'+i+'"></button>' for i in ['sample','clear','build','pdf-preview-btn','pdf-prepare','pdf-download','pdf-cancel'])+''.join('<div id="'+i+'"></div>' for i in ['pdf-title','pdf-note','pdf-template-label','pdf-format-label','pdf-status','pdf-preview-note','pdf-preview'])+'</body>')
        page.add_script_tag(path=str(files[0]))
        page.evaluate("""()=>{let ready=false;window.revokes=0;const create=URL.createObjectURL.bind(URL),revoke=URL.revokeObjectURL.bind(URL);URL.createObjectURL=b=>window.testURL=create(b);URL.revokeObjectURL=u=>{window.revokes++;revoke(u)};window.ui=WorknelyPDFUI.mount(document,window,{}, {state:()=>({ready,busy:false}),clear:()=>{ready=false},prepare:async()=>{ready=true;return {ok:true}},take:()=>({ok:true,bytes:new Uint8Array([37,80,68,70])})});}""")
        page.click('#pdf-prepare')
        page.click('#pdf-download')
        assert page.evaluate("async()=>!!window.testURL&&(await fetch(window.testURL)).ok")
        if mode=='clear': page.click('#clear')
        elif mode=='input': page.fill('#fullName','synthetic')
        elif mode=='pagehide': page.evaluate("dispatchEvent(new Event('pagehide'))")
        elif mode=='pageshow': page.evaluate("dispatchEvent(new PageTransitionEvent('pageshow',{persisted:true}))")
        else: page.wait_for_timeout(31000)
        assert page.evaluate("async()=>{try{await fetch(window.testURL);return false}catch{return true}}")
        assert page.evaluate("window.revokes===1")
        print(engine,mode,'PASS',flush=True)
        page.close()
    browser.close()
