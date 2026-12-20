from pathlib import Path
import tempfile, subprocess, os, zipfile

with tempfile.TemporaryDirectory(dir=".") as tmp:
    path = Path(tmp) / "Octane"
    archive = Path(tmp) / "Octane-Linux.zip"
    with zipfile.ZipFile(archive, "w", zipfile.ZIP_DEFLATED) as z:
        for p in [
            Path("Avvia.sh"),
            Path("README.md"),
            Path("LICENSE"),
            Path("requirements.txt"),
            Path("importa.py"),
            *Path("docs").glob("*.md"),
            *Path("docs/img").glob("*.png"),
            Path("Atlante.png"),
            Path("Rimessa.png"),
            Path("Parco.png"),
            Path("Novita.png"),
            Path("Muscle.png"),
            Path("Sterzate.png"),
            Path("Sterzate-60.png"),
            Path("Piloti.png"),
            Path("Volti.png"),
            *Path("gioco").glob("*.py"),
            *Path("gioco").glob("*.dat"),
            *Path("gioco/suoni").glob("*.ogg"),
            *Path("gioco/suoni/mt32").glob("*.mid"),
            Path("gioco/suoni/FONTI.md"),
            *Path("gioco").glob("*.png"),
        ]:
            if p.is_file() and p.name not in [
                "partenza.png",
                "passo.png",
                "ponte.png",
                "trattativa.png",
            ]:
                z.write(p, "Octane/" + str(p))
    with zipfile.ZipFile(archive) as z:
        assert z.testzip() is None
        z.extractall(tmp)
    subprocess.run(["python3", "gioco/verifica_presenze.py"], cwd=path, check=True)
    subprocess.run(["python3", "gioco/verifica_raduno.py"], cwd=path, check=True)
    subprocess.run(["python3", "gioco/verifica_legami.py"], cwd=path, check=True)
    subprocess.run(["python3", "gioco/verifica_scuderie.py"], cwd=path, check=True)
    subprocess.run(["python3", "gioco/verifica_recupero.py"], cwd=path, check=True)
    subprocess.run(["python3", "gioco/verifica_passaporto.py"], cwd=path, check=True)
    subprocess.run(["python3", "gioco/verifica_leggende.py"], cwd=path, check=True)
    subprocess.run(["python3", "gioco/verifica_traguardi.py"], cwd=path, check=True)
    subprocess.run(["python3", "gioco/verifica_rimessa.py"], cwd=path, check=True)
    subprocess.run(["python3", "gioco/verifica_audio.py"], cwd=path, check=True)
    subprocess.run(["python3", "gioco/verifica_ambiente.py"], cwd=path, check=True)
    subprocess.run(["python3", "gioco/verifica_voci.py"], cwd=path, check=True)
    subprocess.run(["python3", "gioco/verifica_sterzo.py"], cwd=path, check=True)
    subprocess.run(["python3", "gioco/verifica_confronto.py"], cwd=path, check=True)
    subprocess.run(["python3", "gioco/verifica_assetto.py"], cwd=path, check=True)
    subprocess.run(["python3", "gioco/verifica_rapporti.py"], cwd=path, check=True)
    subprocess.run(["python3", "gioco/verifica_forature.py"], cwd=path, check=True)
    subprocess.run(["python3", "gioco/verifica_gomme.py"], cwd=path, check=True)
    subprocess.run(["python3", "gioco/verifica_pad.py"], cwd=path, check=True)
    subprocess.run(["python3", "gioco/verifica_modelli.py"], cwd=path, check=True)
    subprocess.run(["python3", "gioco/verifica_usura.py"], cwd=path, check=True)
    subprocess.run(["python3", "gioco/verifica_club.py"], cwd=path, check=True)
    subprocess.run(["python3", "gioco/verifica_viaggio.py"], cwd=path, check=True)
    subprocess.run(["python3", "gioco/verifica_posta.py"], cwd=path, check=True)
    subprocess.run(["python3", "gioco/verifica_scocca.py"], cwd=path, check=True)
    subprocess.run(["python3", "gioco/verifica_motori.py"], cwd=path, check=True)
    subprocess.run(["python3", "gioco/verifica_notte.py"], cwd=path, check=True)
    subprocess.run(["python3", "gioco/verifica_kit.py"], cwd=path, check=True)
    subprocess.run(
        [
            "python3",
            "-c",
            """import pacific as p
pg=p.pg
pg.display.init()
for k in [pg.K_l, pg.K_h,pg.K_p,pg.K_e,pg.K_TAB,pg.K_x]:pg.event.post(pg.event.Event(pg.KEYDOWN,key=k))
pg.time.set_timer(pg.QUIT,1200,1)
p.play()
assert p.mode=='section' and p.bench_state['outside'] and p.bench_state['exploded']==1
print('OK',p.s.get_bitsize(),len(p.s.get_palette()))
""",
        ],
        cwd=path / "gioco",
        env=dict(os.environ, SDL_VIDEODRIVER="dummy", SDL_AUDIODRIVER="dummy"),
        check=True,
    )
    archive.replace("Octane-Linux.zip")
