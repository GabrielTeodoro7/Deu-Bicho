#pragma once
// DEU BICHO! — Gabriel Teodoro / GATEON Games
// Every spoken line. Subtitles hold 90 characters. Show with UTF8_TO_TCHAR(Line.text).
#include "CoreMinimal.h"
namespace deubicho {
static_assert(sizeof("ç")==3, "Script.h needs UTF-8 literals: compile with /utf-8");
namespace Who { enum : uint8 { Zeca, Marlene, Filo, Juca, Binho, Pipoca, Dom, Tonhao, Nino, Lia, Bolota, Celia, Tropeco, Count }; }
inline constexpr const char* WhoName[Who::Count]={"Zeca","Marlene","Dona Filó","Juca","Binho","Pipoca","Dom Guaxin",
  "Tonhão","Nino","Lia","Bolota","Célia","Tropeço"};
struct FLine { uint8 who; const char* text; };
enum class EHint : uint8 { None, True, Lie };
struct FAnnouncement { uint8 weight; EHint hint; const char* text; }; // weight: 0 commercial, 3 disturbing

inline constexpr FLine Opening[]={
  {Who::Pipoca,"Mãe, barriga pode roncar tão alto que acorda vizinho?"},
  {Who::Marlene,"A sua pode. Ontem o tatu de baixo reclamou."},
  {Who::Juca,"Dividi minha bolacha em seis. Virou farelo, mas farelo justo."},
  {Who::Zeca,"O que sobrou na despensa?"},
  {Who::Marlene,"Meio pão, duas sardinhas e um limão que já desistiu."},
  {Who::Filo,"Põe sete pratos na mesa."},
  {Who::Binho,"São seis bocas, vó."},
  {Who::Filo,"Eu sei contar, menino."},
  {Who::Zeca,"O HappyMart joga comida fora toda noite. Hoje a gente chega antes do lixo."},
  {Who::Marlene,"Só comida, Zeca. Pega e volta."},
  {Who::Pipoca,"Pai? Se tiver pudim, eu finjo que não pedi."},
  {Who::Zeca,"Dorme. Você vai acordar com barulho de panela."},
};
inline constexpr FLine Homecoming[]={ // after chapter 1
  {Who::Marlene,"Você está fedendo a freezer. Vem cá."},
  {Who::Pipoca,"Ele voltou! E o pudim veio junto!"},
  {Who::Juca,"Arroz, milho, salsicha... Pai, isso aqui é um extintor?"},
  {Who::Zeca,"Estava escuro."},
  {Who::Filo,"Devagar, Binho. A comida não foge. Quem fugiu foi seu pai."},
  {Who::Binho,"Vó, minha barriga parou de doer. É isso que é ficar cheio?"},
  {Who::Marlene,"É isso, filho."},
  {Who::Juca,"Essa lata não tem rótulo. E está quente."},
  {Who::Zeca,"Eu não peguei isso."},
  {Who::Pipoca,"Tem uma coisa escrita embaixo: \"Validade: não.\""},
  {Who::Filo,"Larga essa lata, Pipoca. Agora."},
  {Who::Marlene,"Zeca. Tem um carro parado lá fora. De farol apagado."},
};
inline constexpr FLine MeetDom[]={
  {Who::Dom,"Sentem. Nessa não. Essa cadeira é do provolone."},
  {Who::Zeca,"A gente só queria dar comida para as crianças."},
  {Who::Dom,"Eu sei. Arroz, milho, salsicha e um pudim. O pudim me comoveu."},
  {Who::Dom,"A lata sem rótulo, não. A lata é minha."},
  {Who::Zeca,"Pode levar. Ninguém abriu."},
  {Who::Dom,"Ótimo. Quem abre costuma perder a hora de ir embora."},
  {Who::Dom,"Mas lata que passeia espanta freguês. Vocês me devem oitenta."},
  {Who::Marlene,"Oitenta o quê?"},
  {Who::Dom,"Jantares, minha senhora. Dinheiro não se come. Eu tentei."},
  {Who::Zeca,"E se a gente disser não?"},
  {Who::Dom,"A porta é ali. Eu tenho muito respeito por portas."},
  {Who::Dom,"Existem mais quatro latas. Tragam, e eu desconto. Sou um monstro razoável."},
  {Who::Marlene,"O senhor não come? A mesa está cheia."},
  {Who::Dom,"Eu gosto de olhar."},
  {Who::Dom,"Ah, antes que eu esqueça. A Dona Filó ainda põe sete pratos?"},
};
inline constexpr FLine Freedom[]={
  {Who::Dom,"Esse caderno tinha trinta anos de gente."},
  {Who::Zeca,"Agora tem trinta anos de confete."},
  {Who::Dom,"Vocês não sabem do que estão abrindo mão."},
  {Who::Marlene,"Sabemos. De jantar olhando para o senhor."},
  {Who::Binho,"Vó, por que sete pratos? Somos seis."},
  {Who::Filo,"Porque sim, menino. Come."},
};
inline constexpr FLine Deal[]={
  {Who::Dom,"Assina aqui. E aqui. A caneta também é minha."},
  {Who::Juca,"Pai, a despensa encheu sozinha."},
  {Who::Marlene,"De novo. É a terceira vez hoje."},
  {Who::Pipoca,"Mãe, me mede? Você disse que eu ia crescer até o Natal."},
  {Who::Marlene,"O risco está no mesmo lugar, filha."},
  {Who::Binho,"Alguém lembra como é ficar cheio?"},
};
inline constexpr FLine Secret[]={
  {Who::Lia,"São oito da manhã. A loja está lotada. Aperta o play."},
  {Who::Zeca,"\"Atenção, clientes. Esta é a voz de quem nunca bateu o ponto de saída.\""},
  {Who::Juca,"Eles largaram os carrinhos. Pai, eles largaram tudo!"},
  {Who::Marlene,"Fecharam a rede. Está no rádio."},
  {Who::Lia,"Tem uma lista de unidades aqui. Duzentos e doze endereços."},
  {Who::Zeca,"Duzentos e doze?"},
};
inline constexpr FLine Hidden[]={
  {Who::Zeca,"Corredor sete. Toalha, sete pratos, uma vela. Ele está vindo."},
  {Who::Marlene,"Ninguém corre."},
  {Who::Pipoca,"Ele parou. Ele não gritou."},
  {Who::Filo,"Senta, menino. Todo mundo já comeu."},
  {Who::Binho,"Vó, ele está chorando?"},
  {Who::Filo,"Está mastigando. Deixa ele."},
  {Who::Filo,"Pronto, Beto. Seis horas. Pode bater o ponto."},
};
inline constexpr FLine DomRadio[]={
  {Who::Dom,"Aqui é Dom Guaxin. Se outra voz disser que sou eu, seja educado e corra."},
  {Who::Dom,"O gorgonzola fica no fundo. Não é da missão. É pela minha paz."},
  {Who::Dom,"Vocês pararam de falar. Ou deu bicho, ou estão mastigando. Respondam."},
  {Who::Dom,"Esse corredor eu não conheço. Eu conhecia todos."},
  {Who::Dom,"Ouvi vidro. Vou descontar. Era azeitona? Vou descontar em dobro."},
  {Who::Dom,"Quando ele gritar, vocês têm um segundo. Alguém pagou caro por esse segundo."},
  {Who::Dom,"Não perguntem como eu sei o número da doca. Andem."},
  {Who::Dom,"Um de vocês respira pela boca. Não vou dizer quem, Bolota."},
  {Who::Dom,"Arremessaram um presunto? Um presunto? Tem gente ouvindo."},
  {Who::Dom,"A moça da câmara fria só quer esquentar as mãos. Não emprestem as suas."},
  {Who::Dom,"Levem a lata em pé. Se ela esquentar, andem mais rápido."},
  {Who::Dom,"Quem segura a porta sai por último. Não escolham alguém de quem vão sentir falta."},
  {Who::Dom,"Eu mandaria reforço. Ele leu o endereço e pediu férias."},
  {Who::Dom,"Ficaram com pena do Fiscal? Eu também já tive. Sai caro."},
  {Who::Dom,"São quase seis. Voltem. Digo, voltem com a mercadoria. Foi o que eu disse."},
};
// A hint marked True must stay true in the rules: change the monster, change the line.
inline constexpr FAnnouncement Loudspeaker[]={
  {0,EHint::None,"Leve três iogurtes e pague dois. O terceiro vence hoje, corra."},
  {0,EHint::None,"Pão quentinho às dezessete horas. Agora são vinte e três e dez."},
  {0,EHint::None,"Dono do Fusca bege: o farol ficou aceso. Desde terça."},
  {0,EHint::None,"Quarta é dia de feira. A banana amadureceu. O preço, ainda não."},
  {0,EHint::True,"Derrubou, a gente arruma. Nosso Fiscal não resiste a uma bagunça."},
  {0,EHint::True,"Saída noturna somente pela Doca 07. Tenha suas compras em mãos."},
  {1,EHint::Lie,"Nossos armários são seguros. Use sempre o mesmo, ele já tem seu cheiro."},
  {1,EHint::True,"O açougue atende pelo som. Retire sua senha em silêncio."},
  {1,EHint::True,"Se o açougueiro parou de assobiar, ele já anotou o seu pedido."},
  {1,EHint::Lie,"No escuro, nosso Fiscal enxerga melhor. Mantenha a lanterna acesa."},
  {1,EHint::None,"Encontramos uma criança no corredor três. Ela diz que trabalha aqui."},
  {1,EHint::None,"Atenção, clientes. Encontramos um guaxinim perdido no corredor sete."},
  {2,EHint::Lie,"O Fiscal encerrou o expediente. Pode sair de dentro do armário."},
  {2,EHint::True,"O Fiscal decora esconderijos. Varie, por favor. Ele se magoa."},
  {2,EHint::True,"Funcionário do mês: o mesmo do mês passado. E de 1996."},
  {2,EHint::Lie,"É permitido correr no açougue. O piso abafa os seus passos."},
  {2,EHint::None,"Senhora de vestido azul, seu marido espera no caixa. Os dois esperam."},
  {2,EHint::None,"Funcionários, não olhem para o teto. Ele fica sem jeito."},
  {3,EHint::True,"Ele sempre grita um segundo antes. Vocês nunca se perguntaram por quê?"},
  {3,EHint::Lie,"A Doca 07 foi lacrada. Fique conosco. Tem lugar na prateleira."},
  {3,EHint::True,"Nada vence nesta loja. Nem o leite. Nem o pessoal da noite."},
  {3,EHint::Lie,"Zeca, é a Marlene. Larga a comida e vem para o fundo da loja."},
  {3,EHint::None,"A loja fecha em dez minutos. A loja fecha em dez minutos. Em dez anos."},
  {3,EHint::True,"Beto, sua mãe ligou. O prato está na mesa."},
};
inline constexpr FLine Bots[6][5]={ // brave, scared, clever, greedy, careful, clumsy
  {{Who::Tonhao,"Eu vou na frente. Se eu gritar, foi grito de guerra."},
   {Who::Tonhao,"Ele tem esse tamanho todo? Ótimo. Mais canela."},
   {Who::Tonhao,"Larguei a sacola e peguei o companheiro. Sacola tem no caixa."},
   {Who::Tonhao,"Medo eu tenho. Só não dou carona."},
   {Who::Tonhao,"Segura minha mochila. E a mochila reserva. Já volto."}},
  {{Who::Nino,"Não estou tremendo. O piso é que está nervoso."},
   {Who::Nino,"Contei nove lâmpadas. Agora são oito e um barulho."},
   {Who::Nino,"Se eu desmaiar, me deixa no corredor das fraldas."},
   {Who::Nino,"Esse armário está ocupado. Por mim. Desde que a gente chegou."},
   {Who::Nino,"Eu fiquei. Fechei o olho, mas fiquei."}},
  {{Who::Lia,"Ele parou para arrumar a prateleira. Temos o tempo de seis latas."},
   {Who::Lia,"Sem luz ele vê menos. A gente também, mas a gente já sabia."},
   {Who::Lia,"Barulho no corredor dois, nós no corredor cinco. Joga a panela."},
   {Who::Lia,"O crachá é de 1996 e a foto não para de mudar. Anota isso."},
   {Who::Lia,"Meu plano tem três partes. A terceira é correr."}},
  {{Who::Bolota,"Peguei quatro presuntos. Um é para dividir."},
   {Who::Bolota,"Não é peso. É jantar em movimento."},
   {Who::Bolota,"Se eu cair, salvem o queijo. Depois eu. Mas o queijo."},
   {Who::Bolota,"Eu mastiguei de boca fechada! Isso é ser furtivo!"},
   {Who::Bolota,"Esse pudim é da Pipoca. Eu só dei uma lambida de segurança."}},
  {{Who::Celia,"Um, dois, três, quatro. Estamos todos. Vou contar de novo."},
   {Who::Celia,"Pisa onde eu piso. Aquele molho ainda está fresco."},
   {Who::Celia,"Nesse armário a gente já entrou. Ele lembra. Escolhe outro."},
   {Who::Celia,"Falta um. Ninguém sai por essa doca enquanto faltar um."},
   {Who::Celia,"Trouxe curativo, barbante e um lanche para quem chorar."}},
  {{Who::Tropeco,"O carrinho me atacou primeiro."},
   {Who::Tropeco,"Achei o milho! A loja inteira também achou."},
   {Who::Tropeco,"Eu entrei no armário. O armário entrou nas panelas."},
   {Who::Tropeco,"Derrubei tudo e ele parou para arrumar. Foi estratégia. Anotem."},
   {Who::Tropeco,"Meu rabo sempre chega depois, e nunca chega sozinho."}},
};
inline constexpr FLine Family[]={ // between nights
  {Who::Filo,"O Beto comia em pé, com pressa. Eu dizia: senta, menino, a comida espera."},
  {Who::Filo,"Esse prato não é sobra. É lugar."},
  {Who::Marlene,"Deixei a luz da entrada acesa. Eu sei que é perigoso. Deixei mesmo assim."},
  {Who::Marlene,"Você dormiu de mochila. Fui tirar e você segurou com força."},
  {Who::Marlene,"A cesta do Dom Guaxin veio com laço. É nó de quem volta para cobrar."},
  {Who::Juca,"Fiz um quadro da dívida. O Binho desenhou chifre no Dom. Ficou parecido."},
  {Who::Juca,"Me leva, pai. Eu sei ficar quieto. Fiquei quieto a semana toda."},
  {Who::Binho,"Hoje eu comi até ficar cheio. Aí comi mais um, de exibido."},
  {Who::Binho,"Perguntaram onde você trabalha. Falei: reposição. Só que ao contrário."},
  {Who::Pipoca,"Marquei minha altura na parede. Cresci um feijão."},
  {Who::Pipoca,"Fiz um crachá para você. Nome: PAI. Turno: todos."},
  {Who::Pipoca,"Guardei pudim para você. Ele diminuiu um pouco no caminho."},
};
}
