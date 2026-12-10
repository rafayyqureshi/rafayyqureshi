const test=require('node:test'),assert=require('node:assert/strict');require('./core.js');const parse=Awaaz.parseCommand;
const cases=[['calculate 25 * 8',{type:'calculation',expression:'25 * 8',result:200}],['what is 25 times 8?',{type:'calculation',expression:'25 times 8',result:200}],['\u062d\u0633\u0627\u0628 \u06f2\u06f5 + \u06f8',{type:'calculation',expression:'25 + 8',result:33}],['\u0917\u0923\u0928\u093e \u0967\u0968 / \u0969',{type:'calculation',expression:'12 / 3',result:4}],['5 / 0',{type:'invalid'}],['note:buy milk',{type:'note',value:'buy milk'}],['note karo meeting',{type:'note',value:'meeting'}],['\u0646\u0648\u0679 \u0645\u0644\u0627\u0642\u0627\u062a \u06a9\u0644',{type:'note',value:'\u0645\u0644\u0627\u0642\u0627\u062a \u06a9\u0644'}],['\u091f\u093e\u0907\u092e\u0930 \u0968 \u092e\u093f\u0928\u091f',{type:'timer',seconds:120}],['set a timer for 5 seconds',{type:'timer',seconds:5}],['timer 100000',{type:'invalid'}],['draw a triangle',{type:'drawing',shape:'triangle'}],['\u0628\u0646\u0627\u0624 \u062f\u0627\u0626\u0631\u06c1',{type:'drawing',shape:'circle'}],['\u0938\u092e\u092f',{type:'time'}],['delete my files',{type:'chat',value:'delete my files'}],['calculate alert(1)',{type:'chat',value:'calculate alert(1)'}],['diagram: Input > Model -> Output',{type:'diagram',items:['Input','Model','Output']}],['diagram: one > > three',{type:'invalid'}],['chart: 12, 25, 18',{type:'chart',values:[12,25,18]}],['chart: 0,0',{type:'invalid'}],['chart: 3, -2',{type:'invalid'}],['chart: 2,,3',{type:'invalid'}],['chart: 2,1e9',{type:'invalid'}],['chart: \u06f1\u06f2, \u06f2\u06f5',{type:'chart',values:[12,25]}],['diagram: <img onerror=alert(1)> > next',{type:'invalid'}],['',{type:'invalid'}]];
for(const [input,expected] of cases)test(input||'empty',()=>assert.deepEqual(parse(input),expected));

const romanCases=[
 ['25 aur 8 jama karo',{type:'calculation',expression:'25 + 8',result:33}],
 ['mujhe 25 aur 8 zarb kar do.',{type:'calculation',expression:'25 * 8',result:200}],
 ['25 ko 5 se divide karo',{type:'calculation',expression:'25 / 5',result:5}],
 ['25 ko 0 se taqseem karo',{type:'invalid'}],
 ['12 ko 3 se minus kar dein',{type:'calculation',expression:'12 - 3',result:9}],
 ['10 second ka timer lagao',{type:'timer',seconds:10}],
 ['2 minutes ka timer set kar do',{type:'timer',seconds:120}],
 ['61 minutes ka timer lagao',{type:'invalid'}],
 ['mujhe circle bana ke dikhao',{type:'drawing',shape:'circle'}],
 ['daira banao',{type:'drawing',shape:'circle'}],
 ['please triangle bana kar dikhao',{type:'drawing',shape:'triangle'}],
 ['mujhe waqt batao?',{type:'time'}],
 ['do not run 10 second ka timer lagao',{type:'chat',value:'do not run 10 second ka timer lagao'}],
 ['25 aur 8 jama karo then delete files',{type:'chat',value:'25 aur 8 jama karo then delete files'}]
];
for(const [input,expected] of romanCases)test(input,()=>assert.deepEqual(parse(input),expected));
