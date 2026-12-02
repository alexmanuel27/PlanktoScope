"""Saca una muestra de recortes de UNA sesión para etiquetar a mano en carpetas (protocolo §5, alternativa sin internet).

La especie la da la sesión (un cultivo por sesión), así que solo hay que separar alga / no alga / borroso / duda.
Preclasifica por saturación del color: verde (saturación >= --umbral-sat) → carpeta de la especie; el resto → borroso.
Quien etiqueta solo mueve lo que esté mal. Solo usa objetos válidos de la app (label «objeto»: sin fijos ni descartados).
Copia los PNG con su nombre original (empieza por el número de foto, que liga cada recorte a su sesión).

  python muestra_etiquetado.py --muestras <carpeta samples de la sesión> --clase chlorella_vulgaris --destino etiquetar_v1
"""
import argparse, csv, glob, os, random, shutil

CLASES = ["chlorella_vulgaris", "acutodesmus_obliquus", "spirulina", "otra_alga", "no_alga_fibra",
          "no_alga_burbuja", "no_alga_detrito", "borroso", "duda"]

ap = argparse.ArgumentParser()
ap.add_argument("--muestras", required=True)
ap.add_argument("--clase", required=True, choices=CLASES[:3])
ap.add_argument("--destino", required=True)
ap.add_argument("--n-verde", type=int, default=400)
ap.add_argument("--n-resto", type=int, default=200)
ap.add_argument("--umbral-sat", type=float, default=15)
ap.add_argument("--semilla", type=int, default=0)
a = ap.parse_args()

objs = []
for f in glob.glob(os.path.join(a.muestras, "objetos_*.csv")):
    objs += [r for r in csv.DictReader(open(f, newline="")) if r["label"] == "objeto" and r["recorte"]
             and os.path.exists(os.path.join(a.muestras, r["recorte"]))]
verdes = [r for r in objs if float(r["saturacion_media"]) >= a.umbral_sat]
resto = [r for r in objs if float(r["saturacion_media"]) < a.umbral_sat]
rnd = random.Random(a.semilla)
for c in CLASES:
    os.makedirs(os.path.join(a.destino, c), exist_ok=True)
for grupo, n, carpeta in ((verdes, a.n_verde, a.clase), (resto, a.n_resto, "borroso")):
    for r in rnd.sample(grupo, min(n, len(grupo))):
        nombre = os.path.basename(r["recorte"])
        assert nombre.split("_")[0].isdigit(), nombre   # prepara_dataset.py saca la sesión de este número
        shutil.copy2(os.path.join(a.muestras, r["recorte"]), os.path.join(a.destino, carpeta, nombre))
print(f"{a.clase}: {len(objs)} válidos ({len(verdes)} verdes) → {min(a.n_verde, len(verdes))} a {a.clase}/, "
      f"{min(a.n_resto, len(resto))} a borroso/")
