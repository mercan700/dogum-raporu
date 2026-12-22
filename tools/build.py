"""Packs the skill into dist/dogum-raporu.zip for upload on claude.ai. Personal reports never go in."""
import pathlib,zipfile
R=pathlib.Path(__file__).parents[1]; S=R/"skills"/"dogum-raporu"; out=R/"dist"/"dogum-raporu.zip"; out.parent.mkdir(exist_ok=True)
with zipfile.ZipFile(out,"w",zipfile.ZIP_DEFLATED) as z:
    for p in sorted(q for q in S.rglob("*") if q.is_file() and "__pycache__" not in q.parts and q.suffix!=".html"):
        z.write(p,"dogum-raporu/"+p.relative_to(S).as_posix())
    z.write(R/"LICENSE","dogum-raporu/LICENSE")
    print(len(z.namelist()),"files,",out.stat().st_size//1024,"KB")
