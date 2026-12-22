# Números da Fábrica

Decisão de11/11/2026: dois totais, Top10 apps lançados por downloads, Top10 posts por views e data no rodapé. Identidade visual da Sala, barras horizontais e layout para celular. Atualização autorizada em03/12/2026: quebra por rede e evolução das coletas, preservando os totais e rankings.

## Rotina diária —08h00

A rotina já existente passa a coletar **somente**:

- Play Console: instalações totais históricas por app publicado. Não usar aquisições de28dias, ativos ou instalações na faixa como substitutos. Apps em revisão/desenvolvimento ficam fora.
- Instagram, Facebook, YouTube e TikTok: views acumuladas por publicação, ID e data da coleta. Associar cada publicação ao ID da peça no catálogo `pecas`; mesma peça editorial com outro fecho ou republicada permanece na mesma linha, variantes de gancho A/B ficam separadas. Conferir o master em caso de dúvida; não agrupar automaticamente pelo título.

Somente leitura no Chrome, abas próprias e som travado. Sem login, senha, CAPTCHA, gasto, publicação ou alteração de conta. A rotina não agenda nem exclui conteúdo.

Atualize `fontes/observacoes.json`: `jogos` guarda downloads e publicação; `posts` guarda rede/ID/peça/views; `pecas` guarda título e jogo. Todo contador exige fonte e data real. Preserve o inteiro mostrado na tela; strings pt-BR como `1.213` viram1213. Não interpretar rótulos arredondados como contagem exata.

O gerador usa só o último snapshot conhecido de cada rede/ID, inclusive quando a plataforma revisa o contador para baixo. Soma todas as publicações inventariadas para o total e todas as redes por peça para o ranking. Views não são pessoas únicas. Não somar os totais das janelas diferentes de analytics. Foto de perfil e capa não fazem parte do inventário editorial. Exceção documentada: o react de03/11 veio da Meta como contador combinado IG+FB; entra uma vez em `Meta (IG+FB)`. O gerador recusa contadores individuais Meta da mesma peça enquanto esse agregado estiver presente. Na próxima coleta, preferir a separação por rede e substituir o combinado, sem somá-los.

Sem fonte, o item não entra no ranking. Downloads totais ficam `null` se faltar qualquer app publicado; a tela mostra `—`, nunca um falso zero ou soma parcial. Registrar motivo no relatório privado. A data do rodapé é a coleta real, não a execução do script.

```sh
python3 numeros-4577cd/gerar_dados.py
python3 -m unittest discover -s numeros-4577cd -p 'test_*.py'
node --check numeros-4577cd/painel.js
node --test numeros-4577cd/test_painel.cjs test/*.test.cjs tests/*.test.cjs
git diff --check
```

A escrita de `dados.json` é atômica. A saída contém somente os números, rankings e histórico agregados exibidos; a rastreabilidade permanece nas observações agregadas. Nunca inserir credencial, e-mail, informação de jogador, pagamento, conta ou URL de console. A pasta e o repo são públicos: sufixo aleatório/noindex não são autenticação.

## Publicação

Commit como Alisson, sem coautor; abrir PR. Merge automático só quando **todos** os arquivos do diff contra main começam por `numeros-4577cd/` e os testes passam. Qualquer outra pasta exige PR sem merge. Manter noindex/nofollow, fora do sitemap e sem link no site público.

Conferir celular e página publicada. Relatório curto em para-claudio: mudança, print e bloqueios. Se Chrome/painel falhar, não inventar atualização: manter última coleta comprovada e informar data e motivo. Não criar outro agendamento das08h.

## Migração desta versão

Coleta comprovada:10/11/2026.109 publicações editoriais,30 peças. Os contadores do YouTube `jyRUo1_0q5Y` e `GID44TyKCJo` foram corrigidos de1.213/1.222 numéricos para1213/1222, conforme texto da UI e relatório05/11. A migração removeu as demais métricas dos dados atuais; o histórico permanece no Git. Downloads históricos não foram comprovados na coleta anterior e a conexão Chrome está indisponível nesta atualização.

## Coleta real de 23/11/2026

Chrome DevTools restabelecido. Sete apps em produção conferidos; eventos de instalação diários somados em Todos os países, no período 24/11/2021–22/11/2026, anterior ao lançamento de todos os apps (2026). Esta definição inclui reinstalações e não representa jogadores únicos. Total: 81.

Reobservadas 198 publicações editoriais nas quatro redes, incluindo as novas desde 10/11. Seis uploads privados do YouTube, todos com zero na observação histórica, mantêm sua data original; programados não são somados. Total inventariado: 40.568 views. O carrossel de história do MdA e sua adaptação em vídeo são peças distintas. O agrupamento histórico de Marte de 05 e 08/11 foi preservado; a comparação dos masters continua pendente, sem afetar a soma geral de views.

## Quebra por rede e evolução (03/12/2026)

`dados.json` schema3 acrescenta `redes` e `historico_redes`. Os cinco grupos são YouTube, Instagram, Facebook, TikTok e Meta (IG+FB), nesta ordem. Cada rede soma o mesmo universo de últimos contadores válidos do total, antes do limite de Top10. Posts são IDs únicos por rede com contador e fonte confirmados, inclusive zero; não são peças nem seguidores. Duplicatas e snapshots antigos não aumentam a contagem. Média = views/posts; participação = views/total. Rede sem contador permanece null/traço, não zero.

`fontes/historico-redes.json` schema1 preserva as coletas resumidas. O gerador o lê, acrescenta a coleta da fonte e grava histórico e saída com substituição atômica por arquivo. Reexecução idêntica não duplica dados. Cada dia de America/Sao_Paulo fica com sua coleta real mais recente; uma fonte antiga não apaga dias posteriores. Dois contadores diferentes no mesmo instante são recusados. Novas coletas ficam registradas quando a rotina diária já existente roda o gerador; não é necessária nova automação.

Backfill a partir do Git de `fontes/observacoes.json`: primeira coleta schema2 de10/11 (`3e7f408`), depois23/11 (`e219b93`),24 (`f5d3dd9`),25 (`d0f21b6`),26 (`d757446`),27 (`516432c`),28 (`5cfab91`),29 (`296ed63`),30 (`4887683`),01/12 (`aba17a0`),02 (`f3129e1`) e03 (`f4a80be`). A atualização posterior só de downloads03/12 (`af7701f`) tem o mesmo instante/contadores e não duplica a coleta. Fonte schema1 anterior de10/11 já está coberta pela migração daquele dia. Tentativas ND mantiveram a data da coleta anterior e não viraram pontos fictícios. São12 datas disponíveis; não houve nova coleta entre11 e22/11.

A evolução mostra **contadores acumulados disponíveis na coleta**, não views ocorridas naquele dia. Inventário de posts novo, leituras preservadas de datas anteriores e revisões das plataformas afetam diferenças entre snapshots. Não preencher buracos nem distribuir Meta combinado entre IG/FB. A tabela informa esses limites e permite rolagem em celular sem alterar o restante do layout.


## Unity Ads — coleta diária e privacidade (03/12/2026)

A rotina das08h incorpora o retrato Unity coletado pelo responsável pelo Chrome logado, sem criar outro agendamento. Somente leitura em Monetization → Performance/Reporting: tabela por jogo, por formato (rewarded/banner) e por dia; registrar período, fuso e atualização real. Registrar pedidos, impressões, vídeos completos quando disponíveis, receita estimada reportada e eCPM; campos indisponíveis ficam null. Não confundir completos com impressões nem atribuir pedidos de Unspecified aos formatos. Banner não é vídeo completo: N/A. Não calcular fill rate de contadores incompatíveis.

O retrato inicial cobre20/11–03/12, UTC, primeiro dado27/11, atualizado03/12 às23hUTC. O dia03/12 é parcial; não representa o dia BRT fechado. O acumulado é do período informado, não lifetime certificado. Na próxima coleta, preservar início20/11 ou reconciliar histórico antes de chamá-lo acumulado; uma janela móvel de14dias não é acumulado permanente. Não há separação de teste/produção nem vídeos completos neste primeiro relatório.

Os jogos sem linha em alguns dias tiveram zero de pedidos/impressões **derivado por reconciliação**: a soma das linhas diárias disponíveis coincide com o total de cada jogo no mesmo período. Não generalizar ausência como zero em outra coleta. Atribuição das impressões do dia03 a banner deriva dos totais por formato: só Junta tem rewarded no acumulado e nesse dia teve zero impressão. Pedidos por formato continuam indisponíveis. Astrofauna apresenta impressões com zero pedidos no acumulado; preservar a observação, sem corrigir por suposição.

Receita é interna. Publicar **somente faixas amplas**, também para eCPM (valor exato permitiria reconstruir a receita com impressões). USD abaixo de1 vira[0,1); depois[1,10),[10,100) etc. A primeira receita é apenas estimativa baseada em impressões × eCPM arredondado/1000: não é receita exata nem recebimento. O valor nativo arredondado a zero não comprova receita exata zero. A faixa BRL deriva dos extremos da faixa USD, arredondados para fora; nunca do valor financeiro privado. Conversão inicial PTAX venda BCB03/12:5,6065, referência informativa, sem equivalência com câmbio de pagamento. Sem cotação, BRL permanece indisponível.

Retrato interno, eCPMs pontuais, proveniência do painel e reconciliação ficam **fora de todo repositório público**, na ponte privada. Importação:

```sh
python3 numeros-4577cd/gerar_dados.py --unity-privado /caminho/privado/SNAPSHOT-UNITY-INTERNO.json
```

O schema interno é1, com coletado_em (dia), atualizado_em (ISO com fuso), cambio opcional, receita_metodo (reportada ou estimada_ecpm_arredondado) e dois periodos (dia/acumulado). Cada período contém inicio/fim/fuso/parcial, total e jogos; jogo contém nome, pedidos/impressoes/videos_completos, receita_usd/ecpm_usd internos e formatos. O módulo valida contadores e concilia totais conhecidos, descarta campos privados e grava só `fontes/unity-publico.json` e `dados.json`. O cache recusa campos financeiros exatos, faixas USD estreitas e conversão BRL que revele valor interno. Testes usam valores financeiros fictícios.

Execução diária sem novo retrato preserva cache e **data Unity anterior**; a coleta social não renova a data da monetização. Falha de leitura exige registrar ND/motivo no relatório privado, não inventar receita nem apagar a última coleta. Nenhuma configuração de anúncios é alterada. Não enviar org ID, URL autenticada, credencial ou valores financeiros exatos no PR, Git ou página.

## Orgânico pós-campanha (16/12/2026)

`fontes/organico-pos-campanha.json` guarda contadores agregados diários Play para Encaixa/MdA. `organico.py` valida dias/jogos/contadores e calcula médias com cobertura, orgânico somente com busca e explorar conhecidos, tendências só com baseline completo e 3 dias pós completos até D−2. Baseline fixa disponível 18/11–03/12, durante 04–15/12, pós desde 16/12. Cada próxima coleta deve reler os dias recentes e atualizar por jogo+data, preservando recibos privados; não há coleta automática no site.

Não atribuído e pagas/diretas não são orgânico nem prova de campanha isolada. Dias ausentes/traços = ND, não zero; médias parciais não substituem a janela completa. DAU não é retenção de coorte. Instalações retidas exigem definição/janela confirmadas: campo ND nesta implantação; retenção D7 não foi usada como substituto. Não comparar esse acompanhamento de novos usuários com o ranking de eventos de instalação, que inclui reinstalações.

## Retenção e receita por jogador (22/12/2026)

`fontes/retencao-receita.json` amplia a coleta diária para todos os oito apps publicados: taxa de retenção de usuários D7, DAU e eventos de desinstalação na Play, com data real, estado preliminar e cobertura. Ler todas as linhas disponíveis, sem preencher dias ausentes. Preservar o rótulo e a data da tabela; não inventar a data da coorte nem confundir usuários com dispositivos. Atualizar o período da nota junto aos registros.

O seletor lido oferece D2/D3/D7/D14/D28. D1 e D30 ficam ND, sem substituir por D2/D28; reavaliar somente com fonte comprovada. Uma taxa zero observada difere de uma tabela sem linhas. Desinstalações incluem eventos, não pessoas únicas; a soma das linhas observadas não é uma série diária completa. Cada métrica tem seu último dia disponível, que pode diferir dos demais jogos.

Receita, eCPM e impressões por jogo/formato seguem na seção Unity. Receita por jogador permanece ND enquanto não houver numerador/denominador no mesmo período, fuso, ambiente e população. Não dividir receita acumulada por DAU de um dia, nem chamar essa razão de LTV de coorte. Valores financeiros exatos e IDs de projetos/contas ficam só na ponte privada; o painel continua usando faixas amplas.

O gerador valida as datas, taxas, contadores e unicidade do jogo antes de publicar. Rodar testes Python+Node da rotina; auto-merge continua restrito a `numeros-4577cd/`. Esta ampliação não autoriza ligar Firebase/GA4, conectar Developer Data/Google Ads ou mudar políticas/consentimento.
