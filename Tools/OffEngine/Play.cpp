// DEU BICHO! • GATEON Games. Terminal rehearsal of the same server simulation.
#include "HappyMart.h"
#include <cctype>
#include <iostream>
#include <random>
#include <string>
int main(int argc,char** argv) {
  using M=deubicho::HappyMart;
  using A=M::Command;
  unsigned seed=argc>1 ? unsigned(std::stoul(argv[1])) : std::random_device{}();
  M m;
  m.Start(seed,argc>2 ? std::stoi(argv[2]) : 1);
  const auto& g=m.State();
  int slot=0;
  std::cout<<"HappyMart | Doca 07 | Semente "<<seed
    <<"\nO caixa registrou uma venda depois de fechar. Copie a fita em S e leve comida até E."
    <<"\nWASD anda, maiúscula corre, z+direção agacha, e interage, . espera, 1-4 troca jogador."
    <<"\nr2 socorre, c2 carrega, x solta, h pede ajuda, k usa kit ou gazua, t2 traz de volta no balcão."
    <<"\n! emergência na doca, - cancela, q sai. Cada linha avança 0,5 s."
    <<"\nF Fiscal | * comida | + kit | G energia | B balcão | f fusível | P prisão | H esconderijo\n";
  while (g.Running()) {
    char map[Dock::Count];
    for (int i=0;i<Dock::Count;++i) {
      char tile=Dock::FFloor{}.Tile(i);
      map[i]=tile=='L'?'.':tile;
    }
    for (int i=0;i<g.Loot.Count;++i) if (g.Loot.Items[i].Cell>=0) map[g.Loot.Items[i].Cell]='*';
    if(m.Medical()>=0)map[m.Medical()]='+';
    if(m.Spare()>=0)map[m.Spare()]='f';
    if(m.DoorClosed())map[M::Door]='#';
    map[M::Security]='S';map[M::Counter]='B';map[M::Switch]='G';map[m.Cage()]='P';
    map[m.Guard()]='F';
    for(int i=0;i<g.Humans;++i) map[g.Crew[i].cell]=char('1'+i);
    for(int j=0;j<Dock::Height;++j) {
      std::cout.write(map+j*Dock::Width,Dock::Width);
      std::cout<<'\n';
    }
    std::cout<<"Fita "<<g.Evidence<<" | comida "<<g.TotalDelivered()<<"/"<<g.Round.LootTarget
             <<" | energia "<<g.Power.powered(M::C::Lights)<<" | saída "<<int(g.Progress()*100)<<"%\n";
    const char* names[]={"saudável","ferido","caído","sangrando","carregado","capturado","em recuperação","morto","recuperado","extraído"};
    for(int i=0;i<g.Humans;++i) std::cout<<i+1<<" "<<names[int(g.Crew[i].state)]<<" mochila "<<g.Bags[i].Carried<<"\n";
    std::string line;
    std::cout<<slot+1<<"> ";
    if(!std::getline(std::cin,line) || line=="q") return 0;
    if(line.empty())line=".";
    if(line[0]>='1' && line[0]<'1'+g.Humans) slot=line[0]-'1';
    else {
      const bool crouch=line[0]=='z' && line.size()>1;
      unsigned char key=line[crouch?1:0];
      const auto index=std::string("dsawercxkth!-").find(char(std::tolower(key)));
      if(index!=std::string::npos && !m.Do(slot,A(index),line.size()>1?line[1]-'1':-1,
           crouch?EStealthMove::Crouch:std::isupper(key)?EStealthMove::Run:EStealthMove::Walk))
        std::cout<<"Ação indisponível.\n";
    }
    m.Tick(.5);
  }
  const char* ending[]={"","Todos saíram com a fita.","Há nomes faltando no registro.",
    "A sirene acordou a vizinhança. Recompensa reduzida.","A fita ficou na loja.","O Fiscal fechou a doca."};
  std::cout<<ending[int(g.Outcome)]<<" Pontos "<<g.Score<<"\n";
}
