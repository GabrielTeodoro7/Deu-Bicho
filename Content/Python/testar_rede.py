"""Abre dois executaveis: um cria a sala, o outro entra por 127.0.0.1 e joga pela rede. Passa uma noite, viaja para a proxima e fecha.
No editor: py testar_rede.py          (convidado chega depois do inicio, no lugar de um parceiro)
           py testar_rede.py junto    (a noite espera os dois)      Registros: Saved/Jogo/Windows/DeuBicho/Saved/Logs/Sala.log e Convidado.log"""
import unreal, os, subprocess, sys
raiz = unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()); exe = os.path.normpath(os.path.join(raiz, 'Saved', 'Jogo', 'Windows', 'DeuBicho.exe'))
janela = ['-windowed', '-ResX=960', '-ResY=540', '-filma']
subprocess.Popen([exe, '/Game/Mapas/HappyMart?listen', '-demonstra', '-viagem', '-LOG=Sala.log'] + janela + (['-amigos=2'] if 'junto' in sys.argv else []))
subprocess.Popen([exe, '127.0.0.1', '-convidado', '-LOG=Convidado.log'] + janela); unreal.SystemLibrary.quit_editor()
