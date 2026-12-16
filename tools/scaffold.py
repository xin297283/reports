"""按 registry.json 生成 分类/项目/页面 结构；不写死任何分类、项目或路由。

用法：
  python scaffold.py                 # 只打印计划与目录树（默认）
  python scaffold.py --apply         # 真正建目录、搬页面、生成首页导航
"""
import json,sys,shutil,pathlib,html

ROOT=pathlib.Path(__file__).resolve().parent.parent
REG=ROOT/'registry.json'


def load():
    doc=json.loads(REG.read_text('utf8'))
    seen=set()
    for c in doc['categories']:
        assert c['id'] and c['id'] not in seen,'分类ID重复或为空'; seen.add(c['id'])
        for p in c['projects']:
            assert p['id'] and (c['id'],p['id']) not in seen,'项目ID重复或为空'; seen.add((c['id'],p['id']))
            for f in p['pages']: assert f['file'].endswith('.html')
    return doc


def project_dir(c,p): return ROOT/c['id']/p['id']


def plan(doc):
    out=[]
    for c in doc['categories']:
        for p in c['projects']:
            d=project_dir(c,p)
            for f in p['pages']:
                src=ROOT/f['file']; dst=d/f['file']
                if src.exists() and not dst.exists(): out.append(('move',src,dst))
                elif not dst.exists(): out.append(('missing',src,dst))
    return out


def landing(doc):
    rows=[]
    for c in doc['categories']:
        for p in c['projects']:
            links=' · '.join(
                f'<a href="{html.escape("/" + c["id"] + "/" + p["id"] + "/" + f["file"])}">{html.escape(f["name"])}</a>'
                for f in p['pages'])
            rows.append(f'<tr><td>{html.escape(c["name"])}</td><td>{html.escape(p["name"])}</td><td>{links}</td></tr>')
    return ('<!doctype html><html lang="zh-CN"><meta charset="utf-8">'
            f'<title>{html.escape(doc["site"])}</title>'
            '<style>body{font:15px/1.7 system-ui,sans-serif;margin:40px auto;max-width:760px;padding:0 16px}'
            'table{border-collapse:collapse;width:100%}td,th{border-bottom:1px solid #ddd;padding:8px;text-align:left}'
            'a{color:#0b62d0;text-decoration:none}a:hover{text-decoration:underline}</style>'
            f'<h1>{html.escape(doc["site"])}</h1>'
            '<table><thead><tr><th>分类</th><th>项目</th><th>页面</th></tr></thead><tbody>'
            +''.join(rows)+'</tbody></table></html>')


def apply(doc):
    for action in plan(doc):
        kind,src,dst=action
        if kind=='move':
            dst.parent.mkdir(parents=True,exist_ok=True); shutil.move(str(src),str(dst))
            print('move',src.relative_to(ROOT),'->',dst.relative_to(ROOT))
        else:
            print('WARN 源文件缺失',src.relative_to(ROOT))
    (ROOT/'index.html').write_text(landing(doc),'utf8')
    print('已生成根导航 index.html（内容来自 registry.json）')


if __name__=='__main__':
    doc=load()
    if '--apply' in sys.argv: apply(doc)
    else:
        for kind,src,dst in plan(doc):
            print(f'{kind:8}',src.relative_to(ROOT),'->',dst.relative_to(ROOT))
        print('\n目录树预览：')
        for c in doc['categories']:
            print(f'  {c["id"]}/   ({c["name"]})')
            for p in c['projects']:
                print(f'  └─ {p["id"]}/   ({p["name"]})')
                for f in p['pages']: print(f'       {f["file"]}   {f["name"]}')
        print('\n加 --apply 才会真正搬动文件')
