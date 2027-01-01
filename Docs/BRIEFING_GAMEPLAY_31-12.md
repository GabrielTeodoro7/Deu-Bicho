DEU BICHO! — RECONSTRUÇÃO DA EXPERIÊNCIA DE GAMEPLAY

Atue como uma equipe profissional de desenvolvimento de jogos da GATEON Games, utilizando Unreal Engine 5.5, C++ e Blueprints.

Analise a build atual e os vídeos de referência enviados. Não quero apenas novas funcionalidades: quero que o jogo inteiro transmita vida, personalidade, humor, peso físico e terror genuíno.

1. Reconstrução do sistema de captura e jaulas

Não faz sentido um guaxinim capturado conseguir abrir sua própria jaula repetidamente e escapar sem consequências.

A captura precisa representar um perigo real.

- O jogador capturado deve depender prioritariamente dos companheiros para ser resgatado.
- Crie diferentes mecanismos de abertura externa: chaves, travas, painéis elétricos e cadeados.
- Permita que o monstro vigie a jaula, intimide o prisioneiro e dificulte o resgate.
- O guaxinim preso pode balançar as grades, pedir ajuda, tentar distrair o monstro e reagir com expressões engraçadas de desespero.
- A captura não deve resultar em ataques infinitos contra o jogador indefeso.

No modo solo, os bots devem conseguir organizar tentativas de resgate.

Caso o jogador esteja completamente sozinho, permita uma fuga de emergência somente em circunstâncias especiais, por exemplo, se tiver encontrado previamente uma ferramenta improvisada. Essa oportunidade deve ser limitada, barulhenta e arriscada.

Não implemente uma interação repetível que simplesmente liberte o jogador sempre que ele apertar um botão.

2. Carrinho de compras com personalidade e física

Transforme o carrinho em uma das mecânicas mais divertidas do jogo.

O guaxinim precisa realmente empurrá-lo, utilizando as duas patas, inclinando o corpo e fazendo força de acordo com o peso transportado.

Implemente:

- Carrinho vazio mais leve e ágil.
- Carrinho cheio mais pesado e difícil de controlar.
- Aceleração, inércia e frenagem progressivas.
- Rodas com rotação sincronizada com o deslocamento.
- Dificuldade para realizar curvas quando estiver carregado.
- Pequenas derrapagens e desequilíbrios.
- Objetos sacudindo dentro do carrinho.
- Produtos caindo em colisões.
- Possibilidade de empurrar o carrinho em dupla.

Crie situações naturalmente engraçadas:

- Uma roda começa a chiar justamente quando todos precisam ficar em silêncio.
- O guaxinim perde o controle do carrinho em uma descida.
- Um companheiro tenta parar o carrinho e acaba sendo empurrado.
- O personagem faz força exagerada para movimentar um carrinho pesado.
- Depois de derrubar alguma coisa, olha discretamente para os lados, tentando descobrir se o monstro ouviu.
- O guaxinim quase cai, solta uma pata do guidão e tenta recuperar o equilíbrio desesperadamente.

Utilize o vídeo enviado como referência de comportamento, não de qualidade gráfica final.

3. Mãos e patas vivas

As mãos estão extremamente paradas na versão atual.

Reconstrua as animações de primeira e terceira pessoa.

As patas devem apresentar:

- Movimentos independentes dos dedos.
- Pegada natural da lanterna.
- Movimentação do pulso.
- Reações à aceleração, frenagem e impactos.
- Animações específicas para segurar diferentes objetos.
- Contato real com maçanetas, escadas, carrinhos e grades.
- Transições naturais ao pegar, carregar, entregar e soltar objetos.

Utilize IK, Control Rig e animações procedurais quando apropriado.

Mantenha a anatomia estilizada de um guaxinim, sem transformar suas patas em mãos humanas artificiais.

4. Física e colisões

Não quero personagens atravessando caixas, paredes, prateleiras ou objetos.

Implemente física utilizando Chaos Physics e colisões adequadas.

Cada objeto deve apresentar comportamento coerente com seu peso, formato e material:

- Caixas leves deslizam ou tombam.
- Caixas pesadas bloqueiam a passagem.
- Latas rolam e produzem barulho.
- Garrafas podem quebrar.
- Objetos empilhados podem desmoronar.
- Prateleiras e paredes não podem ser atravessadas.
- Carrinhos podem ficar temporariamente presos em obstáculos.

O jogador também não deve ficar permanentemente travado por causa de um objeto pequeno. Deve conseguir contorná-lo, movimentá-lo ou superar o obstáculo por uma interação coerente.

Revise os canais de colisão, movimentação com sweeps, detecção de penetração, substepping e CCD quando necessário.

A física precisa contribuir tanto para o humor quanto para o terror.

5. Locomoção dos personagens

Elimine completamente a movimentação quadrada e a sensação de deslizamento.

Trabalhe:

- Transferência natural de peso.
- Sincronização dos pés com o chão.
- Movimento do quadril, cabeça, orelhas e cauda.
- Curvas e mudanças de direção.
- Corrida desesperada.
- Tropeços e recuperação de equilíbrio.
- Movimentação furtiva.
- Animações de escalada com contato real nos degraus.
- Reações corporais ao medo.

Os quatro guaxinins devem apresentar personalidades distintas também por meio de suas animações.

6. Terror verdadeiro e imprevisível

Aumente significativamente a variedade de sustos.

Não dependa apenas de uma mensagem escrita "CORRE!" para criar medo.

Adicione situações como:

- Uma criatura observando silenciosamente atrás de uma prateleira.
- Uma sombra atravessando um corredor vazio.
- Produtos caindo sem explicação aparente.
- Um rosto surgindo na fresta de um armário.
- Uma criatura olhando diretamente para dentro de um esconderijo.
- Sons que imitam a presença de outro guaxinim.
- Um monstro aparecendo ao apagar e reacender a lanterna.
- Falsos sustos que fazem o jogador entrar em pânico por algo inofensivo.

Crie um diretor de terror capaz de variar acontecimentos conforme o comportamento da equipe, com intervalos de recuperação e sem repetir continuamente o mesmo susto.

Cada monstro deve ter movimentos, inteligência, habilidades, personalidade e maneiras próprias de causar medo.

A perseguição precisa parecer uma caçada, não simplesmente uma IA seguindo o jogador pelo caminho mais curto.

7. Humor integrado à gameplay

O jogo não deve ser uma comédia forçada. O humor deve surgir das situações.

Adicione expressões faciais, reações de surpresa, pequenas discussões entre guaxinins, atrapalhações, objetos derrubados e momentos de desespero coletivo.

Exemplos:

- Um guaxinim manda todos ficarem quietos e imediatamente derruba uma lata.
- Um companheiro tenta esconder-se em um armário que já está ocupado.
- Dois guaxinins disputam o mesmo objeto.
- O personagem tenta segurar uma pilha de produtos que começa a cair.
- Um guaxinim tenta ajudar a abrir a jaula enquanto o monstro se aproxima.

Preserve o equilíbrio entre terror e humor. Quando o perigo for real, a tensão deve prevalecer.

8. Ambiente e direção artística

Reconstrua os cenários repetitivos identificados no vídeo.

Reduza o excesso de neon, reflexos artificiais e objetos idênticos espalhados sem propósito.

Cada área do HappyMart deve ter função, identidade visual e características próprias. Adicione desgaste, materiais convincentes, sombras de contato, objetos contextualizados e oportunidades de interação.

Melhore o ritmo de exploração, evitando longos períodos em corredores vazios.

9. Organização da produção

Se houver agentes disponíveis, distribua o trabalho entre especialistas em:

- Animação e rigging.
- Física e colisões.
- Inteligência artificial e terror.
- Gameplay cooperativo e resgate.
- Cenários e iluminação.
- Áudio e humor.
- Testes, desempenho e integração.

Todos devem trabalhar de maneira coordenada, sem implementar sistemas duplicados ou conflitantes.

10. Critérios obrigatórios de entrega

Teste efetivamente as mecânicas em single-player e cooperativo, incluindo bots e situações de desconexão.

Valide especialmente:

- Impossibilidade de atravessar objetos sólidos.
- Animações de mãos sem flutuação ou desencaixe.
- Carrinho reagindo de maneira diferente conforme o peso.
- Resgates de jaula sem exploração de fugas infinitas.
- Ausência de travamentos permanentes.
- Reações convincentes às colisões.
- Sustos variados e comportamento coerente dos monstros.

Trabalhe no repositório GabrielTeodoro7/Deu-Bicho, preservando a autoria de Gabriel Teodoro e GATEON Games. Confira as alterações existentes antes de editar.

Realize commits, testes e verificações do GitHub Actions. Informe honestamente aquilo que não pôde ser compilado ou testado na Unreal.

Não considere esta etapa concluída apenas por criar documentação, código isolado ou protótipos desconectados.

Antes de adicionar novas fases, transforme a fase atual em uma experiência memorável, fluida, assustadora e genuinamente divertida para grupos de amigos e streamers.