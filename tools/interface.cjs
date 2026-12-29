// Artwork for the fictional desktop and new-chat window. All dimensions are
// logical UI pixels. The input is icons and type, never a screenshot.
const { createCanvas, Path2D }=require('@napi-rs/canvas')
const fs=require('node:fs'), lucide=require('lucide')
process.chdir(require('node:path').join(__dirname,'..'))
fs.mkdirSync('build/scene',{recursive:true})
const word=[...fs.readFileSync('assets/scene/brand.svg','utf8').matchAll(/ d="([^"]+)"/g)].map(r=>new Path2D(r[1]))
if (word.length!==8) throw 'Brand artwork'
const W=1808,H=1017,B=277,M=36
let glass=true
let graphite=glass?'#25283b':'#43474b',ink='#16191c',silent=glass?'#52546a':'#898d91',paper='#f8f9fb',white='#ffffff'
const zh='"Microsoft YaHei"',latin='"Segoe UI"',sc='"Noto Sans SC"'
let g,p,ss
function layer(key,w,h,f,r=3) {
    ss=r;p=createCanvas(Math.round(w*r),Math.round(h*r));g=p.getContext('2d')
    g.scale(ss,ss);g.lineCap='round';g.lineJoin='round';f()
    fs.writeFileSync('build/scene/'+key+'.png',p.toBuffer('image/png'))
}
function box(x,y,w,h,r,color,border,width=.85) {
    g.beginPath()
    if(r)g.roundRect(x,y,w,h,r);else g.rect(x,y,w,h)
    if (color){g.fillStyle=color;g.fill()}
    if (border){g.lineWidth=width;g.strokeStyle=border;g.stroke()}
}
function dot(x,y,r,color,edge,w){
    g.beginPath();g.arc(x,y,r,0,Math.PI*2)
    if(color){g.fillStyle=color;g.fill()}
    if(edge){g.lineWidth=w;g.strokeStyle=edge;g.stroke()}
}
function filled(data,color,edge,w=1){
    let path=new Path2D(data)
    if(color){g.fillStyle=color;g.fill(path)}
    if(edge){g.lineWidth=w;g.strokeStyle=edge;g.stroke(path)}
}
function line(path,color=graphite,w=1.1){filled(path,null,color,w)}
function glyph(name,x,y,d,stroke=graphite,lw=1.14){
    g.save();g.translate(x-d/2,y-d/2);g.scale(d/24,d/24)
    for(let [shape,a] of lucide[name]) {
       let pen=lw*24/d
       if(shape==='path')line(a.d,stroke,pen)
       else if(shape==='rect')box(+a.x,+a.y,+a.width,+a.height,+(a.rx||0),null,stroke,pen)
       else if(shape==='line')line('M'+a.x1+' '+a.y1+' L'+a.x2+' '+a.y2,stroke,pen)
       else if(shape==='circle')dot(+a.cx,+a.cy,+a.r,null,stroke,pen)
       else if(shape==='polyline'||shape==='polygon')line('M'+a.points+(shape==='polygon'?' Z':''),stroke,pen)
       else throw Error('shape '+shape)
    }
    g.restore()
}
function text(s,x,y,size=14,color=graphite,align='left',w=400,font=zh){
    g.font=w+' '+size+'px '+font;g.textAlign=align;g.textBaseline='alphabetic';g.fillStyle=color
    const q=g.measureText(s)
    g.fillText(s,x,y+(q.actualBoundingBoxAscent-q.actualBoundingBoxDescent)/2)
    return q.width
}
function mark(x,y,w,tone,symbol=true){
    const ratio=w/(symbol?400.085:1179.947)
    g.save();g.translate(x,y)
    g.scale(ratio,ratio);g.translate(symbol?-305.4735:-1200.716,-305.294)
    g.fillStyle=tone
    if(symbol)g.fill(word[0],'evenodd')
    else for (let j=1;j<8;j++)g.fill(word[j],'evenodd')
    g.restore()
}
function ramp(ax,ay,bx,by,stops){
    let gradient=g.createLinearGradient(ax,ay,bx,by)
    stops.forEach((s,i)=>{if(Array.isArray(s))gradient.addColorStop(...s);else gradient.addColorStop(i/(stops.length-1),s)})
    return gradient
}
function shadow(blur,off,col){g.shadowBlur=blur*ss;g.shadowOffsetY=off*ss;g.shadowColor=col}
function reset(){shadow(0,0,'transparent')}
function ellipsisBubble(x,y){
    g.save(); g.translate(x,y)
    line('M-4.6 2.6 C-7.9 -2.2 -3.3 -6.8 1.4 -5.8 C6 -4.9 7.3 1 4 4.2 Q.9 6.7 -2.7 5.1 L-5.3 5.7Z','#788087',.96)
    for(let i=-1;i<=1;i++)dot(i*2.7,-.15,.68,'#788087')
    g.restore()
}
function windowMenu(){
    if(!glass)box(0,0,W,M,0,paper)
    box(14,13,12,10,2.15,null,silent,1)
    line('M17.5 13V23 M55.5 13.8L51.4 18L55.5 22.2',silent,1)
    line('M86.1 13.8L90.2 18L86.1 22.2',glass?'#52546a73':'#c9cbd0',1)
    ;['文件','编辑','视图','帮助'].forEach((s,i)=>text(s,117+52*i,18.35,14,glass?'#28283c':'#858a90'))
    line('M1688 18.55H1698 M1733 14H1742V23H1733Z M1780 13.7L1789 22.7 M1780 22.7L1789 13.7','#222428',.98)
}
const titles=['春天适合种哪些香草','雨天的电影清单','海边小镇三日游','自制柚子气泡水','月亮的不同名字','给夏天写一封信','胶片相机入门指南','《风吹过灯塔》','周五晚餐做什么','晨跑时的歌单','纸飞机能飞多远','给小猫取个名字','阳台上的薄荷怎么养','一周速写练习','面包发酵时间表','意大利语日常问候','星空摄影笔记']
function list(){
    if(!glass)box(0,0,B,H,0,paper)
    line('M276.67 0V1017',glass?'#36365f20':'#e4e6e9',.66)
    mark(56.3,59.1,80.5,glass?'#222537':'#44484b',false)
    line('M106 58L109.4 61.3L112.8 58 M205 55 H217 M207.1 59H214.9 M209.2 63H212.8',silent,1.02)
    glyph('Search',245,59.25,14,silent,1.05)
    box(8,90,251,30,10,glass?'#ffffff8c':'#eaecf0')
    text('新聊天',40,105.5,14,ink)
    line('M22 99.7H20.3Q18.5 99.7 18.5 101.6V108.6Q18.5 110.35 20.3 110.35H27.55Q29.4 110.35 29.4 108.4V106.9 M21.8 107.1L22.12 104.67L27 99.8C28.6 98.2 30.72 100.3 29.2 101.8L24.28 106.72Z',ink,1.12)
    text('dot',40,136.45,14.4,graphite,'left',400,latin)
    line('M19.3 132.2 C19.4 130.2 22.2 128.7 24.1 130.3 C26.5 129.2 29 130.5 28.95 132.5 C30.8 134.2 30.8 137.1 29 138.3 C28.7 140.27 26.75 141.9 24.8 141.42 C23.4 143.15 20.82 142.1 20.1 140.34 C18.04 140.11 17.05 137.93 17.9 136.13 C16.62 134.8 17.8 132.63 19.3 132.2Z M20.7 135.12Q21.28 134.02 22.6 134.54 M24.92 134.22Q25.52 133.13 26.46 133.68',graphite,.98)
    text('资料空间',40,167.6)
    line('M20.61 162.31Q20.85 160.69 22.58 161.01L27.6 161.54Q29.6 161.7 29.35 163.91L28.91 168.48Q28.83 169.57 27.92 169.91 M18.54 165.34Q18.3 163.47 20.22 163.23L23.53 162.92Q24.7 162.8 25.61 163.61L26.96 164.93Q27.45 165.49 27.55 166.49L27.81 170.54Q27.94 172.55 25.89 172.67L20.98 173Q19.1 173.07 18.98 171.28Z M24.25 163.11 L24.5 164.6 Q24.58 166.15 27.35 165.79',graphite,1.04)
    text('插件',40,198.6)
    line('M27.45 202.61 A6 6 0 1 1 29.95 197.2 Q30.46 200.75 28.3 200.3 L26.2 199 M24.5 195.26 L26.5 197.38 L24.3 199.96 Q23.1 201 21.98 199.9 L20.77 198.65 L23.92 195.63 M22.26 197.2 L21.31 196.18 M26.16 197.98 L26.89 196.93',graphite,1.02)
    text('更多',40,229.5)
    for(let i of [-1,1])for(let j of [-1,1])dot(24+i*3.3,229+j*3.3,2.23,null,graphite,.98)
    text('置顶',16,275.6,14,silent)
    text('夏夜观星地图',16,309.4)
    ellipsisBubble(241,309)
    text('项目',16,355.6,14,silent)
    text('没有项目',16,392.95,14,glass?'#656781':'#bfc3c7')
    text('最近',16,442.5,14,silent)
    g.save();g.beginPath();g.rect(0,462,266,486);g.clip()
    titles.forEach((title,i)=>{
        const y=476.5+31*i
        if(glass&&y>930)return
        text(title,16,y,14)
        if(i===3)ellipsisBubble(241,y)
    })
    g.restore()
    if(!glass)box(0,916,276,55,0,ramp(0,920,0,956,['#f8f9fb00','#f8f9fbda','#f8f9fb']))
    box(269,163,6,630,3,glass?'#3735672a':'#e5e7e9')
    filled('M269 158.5L272 155.5L275 158.5Z M269 961L272 964L275 961Z',glass?'#37356744':'#e2e4e8')
    dot(25,993.5,9.1,'#7769b6')
    text('云',25,993.6,10,'#fff','center',400,zh)
    text('云上旅人',40,993.9,14,silent)
    dot(211,993.75,11.1,null,'#dfe1e4',1.86)
    g.beginPath();g.arc(211,993.75,11.1,-1.5,3.5);g.strokeStyle='#64696e';g.lineWidth=1.8;g.stroke()
    g.save();g.translate(211,993.75);g.rotate(.785398);box(-3.75,-3.75,7.5,7.5,1.2,'#ccd0d3');g.restore()
    filled('M242 987C242 982 249 979 252 983 C257 982 260 987 260 990 C265 994 261 999 259 1000 C258 1005 252 1007 249 1004 C243 1006 240 1001 241 998 C237 996 239 989 242 987Z','#a1a5ab')
    filled('M248 991Q247 988 250 989L254 990Q258 992 254 994L252 995Q249 1002 248 991Z','#fff')
}
function overlayIcons(){
    g.save();shadow(2.4,.55,'#000946a0')
    box(14,18,12,10,2.15,null,'#ffffff',1.11)
    line('M23.3 20.7V25.44',white,1.14)
    line('M55.86 23.33 Q61.99 20.45 68.14 23.33 M57.94 22.4 L58.95 18.93 Q59.4 17.27 60.51 17.8 L62 18.1 L64.84 17.68 Q65.82 17.77 66.2 19.71 L66.69 22.18 M60.76 26.18Q62 25.3 63.23 26.18',white,1.08)
    dot(58.68,26.7,1.98,null,white,1.06);dot(65.35,26.7,1.98,null,white,1.06)
    g.restore()
}
function composer(){
    const x=59,y=44,cy=67
    shadow(24,4,'#0f164a28')
    box(x,y,642,46,23,'#fffffffc');reset()
    box(x+.31,y+.36,641.35,45.25,22.62,null,'#e1e3ea',.78)
    glyph('Plus',x+23,cy,16.4,ink,1.61)
    text('询问 ChatGPT',x+41.5,cy+.12,14.1,'#9ca2a9','left',400,latin+', '+zh)
    let mw=text('6.3 Astra',x+478.9,cy,13,ink,'left',400,latin)
    text('Pro',x+482.75+mw,cy,13,'#8a15f5','left',400,latin)
    glyph('Mic',x+583,cy,14.6,ink,1.12)
    dot(x+619,cy,14.15,'#000')
    ;[3.7,10.8,6.7,3.4].forEach((h,i)=>{let dx=x+614+i*3.4;line('M'+dx+' '+(cy-h/2)+'v'+h,white,1.34)})
}
function title(){
    shadow(6,1.3,'#15103dbd')
    text('随时可以开始。',205,42.3,28,'#fff','center',500,sc)
    reset()
}
function subtitles(){
    g.textAlign='center';g.textBaseline='alphabetic'
    function speech(s,y,fontStyle,fill,width){
        g.font=fontStyle;g.fillStyle=fill
        g.strokeStyle='#17132e9d';g.lineWidth=width
        shadow(4.94,2.03,'#0f0b309e')
        g.strokeText(s,360,y)
        reset()
        g.fillText(s,360,y)
    }
    speech('欢迎回来。',59,'500 37px '+sc,'#ffffff',3.52)
    speech('Welcome back.',99,'600 28px '+latin,'#fffefd',2.59)
}
layer('bar-glass',W,36,windowMenu)
layer('rail-glass',B,H,list)
glass=false
graphite='#43474b'
silent='#898d91'
layer('controls',90,48,overlayIcons,4)
layer('composer',760,134,composer,4)
layer('ready',400,84,title,4)
layer('subtitle',720,130,subtitles,4)


// A clean, anonymous Windows-style desktop. All glyphs, captions, time
// and status indicators belong to this scene.
function handset(){
    g.save()
    shadow(3,1.3,'#0707217a')
    filled('M5.9 4.9L5.9 26.7L11.68 21.31L15.19 29.56L18.9 27.95L15.45 19.97L23.13 19.9 Z',white,'#0b0c10',1.36)
    g.restore()
}
function key(){
    box(12,12,80,80,18.7,ramp(12,12,13,92,['#ffffff','#fbfbfc','#e9ebf1']))
    box(12.36,12.36,79.28,79.28,18.4,null,'#ffffffaf',.73)
    mark(52,51.9,59.6,'#08090b')
}
function corner(){
    shadow(1.3,1,'#050715a8')
    box(8,75,19,18,2.4,white,'#dfecff',.75)
    reset()
    filled('M10.55 90.58Q11.31 81.23 18.71 80.2V76.98L25.1 82.1L18.7 87V83.4Q12.62 84.23 10.55 90.58Z','#2355af')
}
function label(){
    shadow(2.4,1.2,'#050922eb')
    text('ChatGPT',76,18.5,18.6,white,'center',400,latin)
    reset()
}
function win(x,y,w,bg) {
    let a=w*.467,b=w-a
    for(let j=0;j<4;j++)box(x-w/2+(j%2)*b,y-w/2+(j>>1)*b,a,a,.2,bg)
}
function explorer(){
    filled('M-12 -7.6Q-12 -10 -9.84 -10H-2L1.45 -7.5H9.74Q12 -7.5 12 -5.1L11 8.44Q11 9.94 9.45 9.94H-9.45Q-11.45 9.94 -11.45 8.04Z',ramp(0,-10,0,7,['#ffd250','#ea8622','#ba5e08']))
    box(-10,-5.4,20,13,1,'#f0f8ff')
    filled('M-12 -3H-1L1.1 -5.2H12.25L11.13 7Q11 8.44 9 8.44H-9Q-11 8.44 -11.13 7Z',ramp(0,-4,0,9,['#ffe369','#ffca3a']))
    box(-5.7,5,11.4,5.3,1,ramp(0,5,0,10,['#1177ce','#0e65aa']))
    box(-3,5,6,2,.6,'#2c91dc')
}
function edge(){
    filled('M11.1 4.57C8.21 11.89 -1.32 15.05 -8.25 8.92 C-14.2 3.1 -9.24 -7.51 1.21 -5.7 Q-6.48 -1.09 -1.31 3.64 C3.17 7.34 9.3 5.3 11.1 4.57 Z',ramp(0,2,2,12,['#1156b7','#0735a4']))
    filled('M-10.85 5.8C-15.5 -3.75 -6.37 -15.2 4.77 -11.1 C14.44 -7.38 14.72 4.14 5.37 4.42 C2.8 4.55 -.4 3.13 -1.55 .66 C4.68 2.2 4.61 -4.75 -.93 -5.34 C-5.58 -5.87 -10.68 -.24 -10.85 5.8Z',ramp(-10,0,8,-9,['#099ce5','#0cded6','#40dd8d']))
    filled('M-8.9 8.42C-16.8 .41 -7.18 -11.44 .14 -6.43 Q-6.1 -3.5 -4.94 3.13 Q-4.49 8.44 1.45 12Q-5.3 12.75 -8.9 8.42Z',ramp(0,-10,0,11,['#10bdd6','#0786df','#0745bd']))
}
function taskbar(){
    const y=25
    const centers=[650,783,917,965,1013,1061,1109,1157]
    win(centers[0],25,23,ramp(641,14,657,36,['#41c7ff','#1288f5','#1174fa']))
    box(672,9,221,32,16,'#ffffff1b','#fefeff18',.8)
    glyph('Search',690,25,17,'#f8f9ff',1.35)
    text('搜索',709,25.6,13.5,'#eff3fd')
    // A miniature mountain cutout at the right end of the taskbar search.
    g.save();g.translate(868,y)
    dot(5,-3.8,6.2,'#f7c282')
    filled('M-19 9L-6 -7L-1 -3L2 -6L16 9Z','#8195ff')
    filled('M-16 9L-4 -3L0 2L6 -2L17 9Z','#bcc7ff')
    filled('M-23 9Q-5 1 11 5L17 9Z','#7784d8');g.restore()
    box(911,14,17.5,16.3,1.67,'#a2aabd')
    box(906.5,19,16.6,16.25,1.57,'#ecedf3')
    g.save();g.translate(965,y);explorer();g.restore()
    g.save();g.translate(1013,y);edge();g.restore()
    // Store
    box(1056.6,13,8.8,12,3.5,null,'#acb4cc',1.53)
    box(1050.1,16.5,21.8,19.5,2.1,ramp(1050,16,1072,33,['#eef6fc','#bec6dd']))
    ;['#f34627','#6db51a','#0ca1ed','#fcae0f'].forEach((c,i)=>box(1055.87+(i%2)*5.56,21.5+(i>>1)*5.56,4.83,4.83,0,c))
    // Photos
    box(1097.6,14.1,23.2,22.8,3.2,ramp(1098,14,1121,38,['#5978ed','#299ef7','#a1dcfd']))
    dot(1114.7,20.2,2.36,'#fff3ca')
    filled('M1097.61 30.42L1104 23.2L1115.6 36.88H1101.3Q1097.61 36.9 1097.61 33Z','#e3f8ff')
    filled('M1103.5 36.89L1114.5 25.47L1120.8 31V33Q1120.8 36.9 1117.5 36.9Z','#153baf')
    box(1145.2,13.4,23.6,23.6,5.23,'#fbfcff')
    mark(1157,25.25,17.5,'#121214')
    // System tray
    const snow='#f2f5ff'
    glyph('ChevronUp',1574,25,15,snow,1.27)
    text('中',1602,25,14,snow,'center')
    glyph('Wifi',1632,25,16.9,snow,1.39)
    glyph('Volume2',1655,25,17.3,snow,1.3)
    box(1669,20.3,15.9,9,1.65,null,snow,1)
    box(1670.83,22.1,10.55,5.4,.6,snow);box(1686.12,23.4,.96,2.92,.4,snow)
    text('20:36',1760,16.92,12.2,snow,'right',400,latin)
    text('2026/8/12',1760,32.95,12.2,snow,'right',400,latin)
    glyph('Bell',1775,25,14,snow,1.18)
    line('M1798.6 7V43','#bac5ed59',.84)
    // Moon / clouds widget
    g.save();g.translate(32,25);g.scale(.98,.98)
    filled('M4.62 -13C-8.32 -13 -11 1 1 4 Q9 6 13 -4Q3 1 4.62 -13Z','#ffc552')
    filled('M-11 9C-17 9 -16 0 -10 -1C-7 -10 4 -8 5 .1 C12 -1 15 9 7 9Z',ramp(0,-6,0,10,['#fff','#cde1ff','#8dadf2']))
    g.restore()
    text('22°C',53,17.9,12.35,snow,'left',400,latin)
    text('晴间多云',53,33,11.7,'#d5ddf2')
}
layer('pointer',32,36,handset,5)
layer('tile',104,104,key,6)
layer('shortcut',104,104,corner,4)
layer('label',152,38,label,4)
layer('taskbar',1808,50,taskbar)
layer('emblem',160,160,()=>mark(80,80,152,white),4)
