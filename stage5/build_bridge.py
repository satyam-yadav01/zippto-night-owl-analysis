from package_app import dashboard,root
script="""<script>
window.ollieEnabled=true;
function tell(type,extra){parent.postMessage({isStreamlitMessage:true,type:'streamlit:'+type,...extra},'*')}
window.addEventListener('message',e=>{
 if(e.source!==parent||e.data.type!=='streamlit:render')return;
 tell('setFrameHeight',{height:Math.max(950,document.body.scrollHeight)});
 if(e.data.args.reply)window.dispatchEvent(new CustomEvent('received',{detail:e.data.args.reply}))
});
window.addEventListener('load',()=>{
 tell('componentReady',{apiVersion:1});
 new ResizeObserver(()=>tell('setFrameHeight',{height:Math.max(950,document.body.scrollHeight)})).observe(document.body)
});
</script>"""
if __name__=='__main__':
 page=dashboard().replace('<main>',script+'<main>',1)
 page=page.replace("window.addEventListener('message',e=>{\n  const r=e.data?.ollieReply;","window.addEventListener('received',e=>{\n  const r=e.detail;").replace('e.source===parent&&pending','pending').replace("parent.postMessage({ollieRequest:{id,phase,payload}},'*');","tell('setComponentValue',{value:{id,phase,payload},dataType:'json'});")
 (root/'bridge'/'index.html').write_text(page,encoding='utf8')
