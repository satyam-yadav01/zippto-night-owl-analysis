from pathlib import Path
root=Path(__file__).parent
def dashboard():
    return (root/'dashboard.html').read_text(encoding='utf8').replace('__DATA__',(root/'metrics.json').read_text())
if __name__=='__main__':
    (root.parent/'Zippto_Dashboard.html').write_text(dashboard(),encoding='utf8')
