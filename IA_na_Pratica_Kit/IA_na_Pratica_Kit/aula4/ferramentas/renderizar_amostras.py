"""QA visual opcional dos PDFs gerados; nao e necessario para executar o laboratorio."""
import argparse
from pathlib import Path

import pypdfium2 as pdfium

parser = argparse.ArgumentParser()
parser.add_argument("saida", type=Path)
args = parser.parse_args()
args.saida.mkdir(parents=True, exist_ok=True)
dados = Path(__file__).resolve().parent.parent / "laboratorio" / "dados"
for arquivo, paginas in (("manual_aurora.pdf", (1, 17)), ("manual_aurora_extenso.pdf", (120,))):
    with pdfium.PdfDocument(dados / arquivo) as doc:
        for numero in paginas:
            page = doc[numero - 1]
            bitmap = page.render(scale=1.5)
            imagem = bitmap.to_pil()
            destino = args.saida / f"{Path(arquivo).stem}-p{numero}.png"
            imagem.save(destino)
            imagem.close()
            bitmap.close()
            page.close()
            print(destino.name)
