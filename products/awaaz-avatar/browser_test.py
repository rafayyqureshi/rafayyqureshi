"""Headless Chromium UI checks. Voice and mic callbacks are mocked, not hardware tests."""
from pathlib import Path
import json, os, shutil
from playwright.sync_api import sync_playwright
P=Path(__file__).resolve().parent
passed=[]
def check(name,condition):
    assert condition,name
    passed.append(name)
with sync_playwright() as p:
    b=p.chromium.launch(executable_path=os.environ.get('CHROMIUM_PATH') or shutil.which('chromium'),headless=True,args=['--no-sandbox'])
    page=b.new_page(viewport={'width':1360,'height':900},accept_downloads=True)
    errors=[]; page.on('pageerror',lambda e:errors.append(str(e)))
    page.set_content((P/'awaaz-avatar.html').read_text());page.locator('#speak').uncheck()
    check('Initial render',page.title()=='Awaaz Avatar | Virtual human studio')
    def send(s):
        page.locator('#prompt').fill(s);page.locator('#send').click()
    send('calculate 25 * 8');check('Calculation',page.locator('#result .result-value').inner_text()=='200')
    page.locator('#avatar').select_option('female');check('Female switch',page.locator('#character').inner_text()=='Ayla' and 'female' in page.locator('#stage').get_attribute('class'))
    page.locator('#language').select_option('ur-PK');send('\u062d\u0633\u0627\u0628 \u06f2\u06f5 + \u06f8');check('Urdu calculation',page.locator('#result .result-value').inner_text()=='33')
    page.locator('#language').select_option('hi-IN');send('\u0917\u0923\u0928\u093e \u0967\u0968 / \u0969');check('Hindi calculation',page.locator('#result .result-value').inner_text()=='4')
    page.locator('#language').select_option('en-US');send('diagram: Input > Model > Output');check('Flowchart',page.locator('#result .node').all_inner_texts()==['Input','Model','Output'])
    send('chart: 12, 25, 18');check('Chart',page.locator('#result .barrow').count()==3)
    send('draw circle');check('Drawing',page.locator('#result svg circle').count()==1)
    send('note:<img src=x onerror=alert(1)>');check('Safe note text',page.locator('#notes li').inner_text()=='<img src=x onerror=alert(1)>' and page.locator('#notes img').count()==0)
    send('timer 1 second');send('chart: 1,2');page.wait_for_timeout(1300);check('Timer completion independent of workspace',page.locator('#timerline').inner_text()=='Timer finished.' and page.locator('#result .barrow').count()==2)
    send('timer 10 seconds');page.locator('#cancel-timer').click();check('Cancel timer',page.locator('#timerline').inner_text()=='Timer cancelled.')
    with page.expect_download() as d: page.locator('#export').click()
    obj=json.loads(d.value.path().read_text());check('Export session',obj['notes']==['<img src=x onerror=alert(1)>'] and any(a['type']=='chart' for a in obj['actions']))
    page.locator('#clear-notes').click();check('Clear notes',page.locator('#notes li').count()==0)
    send('What is machine learning?');check('Honest command fallback','Enable local AI' in page.locator('#chat .message').last.inner_text())
    page.locator('#clear-chat').click();check('Clear chat',page.locator('#chat .message').count()==1)
    send('diagram: Data > Learning > Prediction');page.screenshot(path=str(P/'desktop.png'),full_page=True)
    page.set_viewport_size({'width':390,'height':844});check('Mobile no horizontal overflow',page.evaluate('document.documentElement.scrollWidth <= innerWidth'));page.screenshot(path=str(P/'mobile.png'),full_page=True)
    page.locator('#reset-session').click();check('Reset session',page.locator('#chat .message').count()==1 and page.locator('#receipt').inner_text()=='No actions executed.')
    with page.expect_download() as d: page.locator('#export').click()
    reset=json.loads(d.value.path().read_text());check('Reset clears session export',reset['notes']==[] and reset['actions']==[])
    check('No JS errors in real UI',not errors)
    mock=b.new_page(viewport={'width':1000,'height':800})
    mock.evaluate('''Object.defineProperty(window,'speechSynthesis',{value:{getVoices:()=>[{lang:'en-US',name:'Mock test voice',voiceURI:'test'}],addEventListener:()=>{},cancel:()=>{},speak(u){window.testUtterance=u;u.onstart();u.onboundary({charIndex:0});}}});window.SpeechSynthesisUtterance=class{constructor(text){this.text=text}};window.SpeechRecognition=class{start(){this.onstart();this.onresult({results:[[{transcript:'calculate 3 + 4'}]]});this.onend();}abort(){}};window.confirm=()=>true;''')
    mock.set_content((P/'awaaz-avatar.html').read_text());mock.locator('#examples button').first.click();check('Mock speech drives speaking state','speaking' in mock.locator('#stage').get_attribute('class'));mock.evaluate('window.testUtterance.onend()');check('Mock speech ends animation','speaking' not in mock.locator('#stage').get_attribute('class'))
    mock.locator('#mic').click();check('Mock mic transcript review',mock.locator('#prompt').input_value()=='calculate 3 + 4');mock.locator('#send').click();check('Reviewed mic executes',mock.locator('#result .result-value').inner_text()=='7');mock.locator('#stop').click();check('Stop animation','speaking' not in mock.locator('#stage').get_attribute('class'))
    b.close()
print(json.dumps({'passed':len(passed),'checks':passed,'note':'Speech and microphone checks mock callbacks; real hardware and model inference not tested.'},indent=2))
