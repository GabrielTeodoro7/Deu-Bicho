"""Gera o jogo executavel em Saved/Jogo/Windows.  No editor: py empacotar.py   (acompanhe em Saved/empacotar.log)"""
import unreal, os, subprocess
raiz = unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()); motor = unreal.Paths.convert_relative_path_to_full(unreal.Paths.engine_dir())
uat = os.path.normpath(os.path.join(motor, 'Build', 'BatchFiles', 'RunUAT.bat')); proj = os.path.normpath(os.path.join(raiz, 'DeuBicho.uproject')); saida = os.path.normpath(os.path.join(raiz, 'Saved', 'Jogo'))
args = [uat, 'BuildCookRun', '-project=' + proj, '-target=DeuBicho', '-platform=Win64', '-clientconfig=Development', '-build', '-cook', '-stage', '-pak', '-iostore', '-compressed', '-prereqs', '-archive', '-archivedirectory=' + saida, '-nocompileeditor', '-installed', '-unattended', '-nop4', '-utf8output', '-map=/Game/Mapas/HappyMart']
log = open(os.path.join(raiz, 'Saved', 'empacotar.log'), 'w'); subprocess.Popen(args, stdout=log, stderr=subprocess.STDOUT, cwd=raiz, creationflags=0x08000000); unreal.log('EMPACOTANDO ' + saida)
