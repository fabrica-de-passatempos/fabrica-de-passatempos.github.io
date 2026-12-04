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
