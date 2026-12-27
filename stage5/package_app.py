from pathlib import Path
root=Path(__file__).parent
def dashboard():
    read=lambda name:(root/name).read_text(encoding='utf8')
    s=read('dashboard.html').replace('__DATA__',read('metrics.json'))
    s=s.replace('<button id="export">Download CSV</button>', '<div><button id="ask">Ask Ollie</button> <button id="export">Download CSV</button></div>')
    return s.replace('<main>',read('owl.html')+'<main>').replace('</script></html>',';</script><script>'+read('owl.js')+'</script></html>')
if __name__=='__main__':
    (root.parent/'Zippto_Dashboard.html').write_text(dashboard(),encoding='utf8')
