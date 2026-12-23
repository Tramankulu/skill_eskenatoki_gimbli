#!/usr/bin/env python3
"""Crea un perfil *independiente* compatible con el catálogo de Deia 0.19.
No modifica la instalación ni el catálogo de origen. Sin dependencias."""
import argparse, hashlib, shutil, tempfile, re
from pathlib import Path
from os import replace

def preparar(destino: Path, mapa: Path, base: Path | None = None):
    destino=destino.resolve(); mapa=mapa.resolve()
    if destino.exists(): raise FileExistsError(f'Ya existe {destino}; elige una carpeta nueva.')
    if not mapa.is_file(): raise FileNotFoundError(mapa)
    if mapa.suffix.lower()!='.glb': raise ValueError('Se requiere un GLB autocontenido.')
    base=base.resolve() if base else None
    if base and (not (base/'modelos.txt').is_file() or base in destino.parents):
        raise ValueError('El perfil base debe contener modelos.txt y no puede contener el destino.')
    destino.parent.mkdir(parents=True,exist_ok=True)
    temporal=Path(tempfile.mkdtemp(prefix='.deia-mapa-',dir=destino.parent))
    try:
        # Copiar el directorio completo conserva archivos .gltf externos, texturas y .bin.
        if base: shutil.copytree(base,temporal,dirs_exist_ok=True)
        catalogo=temporal/'modelos.txt'
        lineas=catalogo.read_text(encoding='utf-8-sig').splitlines() if catalogo.exists() else []
        lineas=[l for l in lineas if l.split('#',1)[0].split('=',1)[0].strip().lower()!='escenario']
        nombre=(re.sub(r'[^a-zA-Z0-9_-]+','_',mapa.stem).strip('_') or 'mapa')+'.glb'
        while (temporal/nombre).exists():nombre='nuevo_'+nombre
        shutil.copy2(mapa,temporal/nombre)
        lineas.extend(['','# Escenario externo',f'escenario = {nombre} escala=1'])
        catalogo.write_text('\n'.join(lineas)+'\n',encoding='utf-8')
        sha=hashlib.sha256((temporal/nombre).read_bytes()).hexdigest()
        if sha!=hashlib.sha256(mapa.read_bytes()).hexdigest():raise IOError('El archivo copiado no coincide.')
        if destino.exists():raise FileExistsError(destino)
        replace(temporal,destino)
        return destino,sha
    finally:
        if temporal.exists():shutil.rmtree(temporal)
def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('destino',type=Path)
    parser.add_argument('--base',type=Path,help='Carpeta de modelos original (opcional).')
    parser.add_argument('--mapa',type=Path,required=True,help='GLB autocontenido a incorporar')
    args=parser.parse_args()
    destino,sha=preparar(args.destino,args.mapa,args.base)
    print(f'Perfil creado: {destino}\nSHA-256: {sha}\nUsa DEIA_MODELOS apuntando a esa carpeta en cliente y servidor.')
if __name__=='__main__':main()
