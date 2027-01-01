"""Abre o executavel empacotado para ele jogar 100 s sozinho e gravar um filme.  No editor: py testar_exe.py"""
import unreal, os, subprocess
raiz = unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()); exe = os.path.normpath(os.path.join(raiz, 'Saved', 'Jogo', 'Windows', 'DeuBicho.exe'))
subprocess.Popen([exe, '-demonstra', '-windowed', '-ResX=1280', '-ResY=720', '-log'] + (['-filma'] if '-filma' in __import__('sys').argv else [])); unreal.SystemLibrary.quit_editor()
