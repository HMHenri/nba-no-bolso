# Basquete no bolso — Segurança e conformidade (40 requisitos)

Versão de referência: **2026.12.29.6** (29/12/2026); quadro dos 40 itens feito na 2026.12.29.3. Auditoria feita pelo agente `.claude/agents/seguranca.md` sobre a 2026.12.29.2, com as correções desta versão.

Este documento é técnico e informativo. **Não é um parecer jurídico.**

**Contexto:**
- App pessoal, gratuito e sem anúncios, para no máximo 4 amigos convidados.
- Site público no GitHub Pages; login Google e banco no Firebase (plano Spark, servidor em São Paulo).
- O mesmo `index.html` também roda como artifact do Claude.
- Repositório público `HMHenri/nba-no-bolso`.

**Legenda:** ✅ Atendido · 🟡 Parcial (o que falta) · 🔴 Pendente (corrigido agora ou depende de decisão do dono) · ⚪ Não aplicável.

## Segurança técnica (1–10)

| # | Requisito | Status | Como está / o que falta |
|---|---|---|---|
| 1 | Autenticação segura | ✅ | Login Google por janela (Firebase Auth), persistência local. As regras exigem `email_verified` e e-mail na lista `allowed/`. O app não tem login próprio. |
| 2 | Controle de acesso | ✅ | `allowed()` protege tudo. Cada pessoa grava só o próprio `players/<uid>`, `picks/<uid>` e `data/users/<uid>/**`; grupos: só o dono administra. **2026.12.29.3** (arquivo `firestore.rules`, falta publicar): administrador comum só mexe em usuários comuns; apelido com no máximo 40 caracteres; nome de grupo com no máximo 60; o código de convite acrescentado tem de ser em nome de quem grava. |
| 3 | Criptografia de dados | ✅ | Em trânsito: HTTPS/TLS em tudo. Em repouso: o Firebase criptografa os dados por padrão. Web Crypto no aparelho não faz falta, porque nada sensível fica no `localStorage` (sem senha, token, e-mail de terceiros nem data de nascimento). |
| 4 | HTTPS / TLS | ✅ | `*.github.io` força HTTPS. Segunda trava no app: `http://` vira `https://` (2026.12.29.3), e a CSP `upgrade-insecure-requests` foi incluída. Nenhum `http://` no código; links de dados só entram com `https://` (`safeUrl`). |
| 5 | Hash de senhas | ⚪ | O app não guarda senha: o login é 100% Google/Firebase. |
| 6 | SQL injection | ✅ | Não há SQL. Códigos que vão para caminhos e chaves do banco passam por limpeza: sala com 6 e convite com 8 caracteres `[A-Z0-9]`, e-mail sem `/`. Ids de grupo são gerados pelo app (`rnd`). |
| 7 | XSS / CSRF | ✅ | Apelidos, grupos, códigos, avisos e logs passam por `esc()`. **2026.12.29.3:** `esc()` também nos textos da ESPN na Tabela e no relógio ao vivo. Teste com apelido, grupo e log maliciosos (`<img onerror>`) nas telas do Basketball Friends, Amigos, #admin e Batalha: nada executou. CSRF não se aplica: não há formulário enviado a servidor próprio, e o Firebase usa token de login em vez de cookie. |
| 8 | Rate limiting | ✅ | **2026.12.29.3:** `rlOk()` com intervalo mínimo e máximo por minuto em Chamar amigo, revanche, criar sala, entrar em sala, código de convite, criar grupo e liberar e-mail (aviso "⏳ Calma"). Já existiam: envio de logs no máximo a cada 20 s, espera de 3 min depois de abandonar a Batalha, `btKeep`, limite de 5 grupos e 50 pessoas. No servidor, o Firestore tem as próprias cotas do plano Spark. |
| 9 | Proteção de APIs | 🟡 | `FB_CFG` é pública por natureza: a proteção está nas regras. **Falta (decisão do dono):** restringir a apiKey por domínio (`hmhenri.github.io`) no Google Cloud Console e, se quiser, ligar o App Check (grátis com reCAPTCHA). ESPN e `data/*.json` são dados públicos. |
| 10 | Auditoria de dependências | 🟡 | Firebase compat 10.14.1 (gstatic) sem SRI: o hash não pôde ser conferido daqui, e um hash errado derrubaria o login. Actions fixadas por tag (`@v4`/`@v5`); pip sem versão nos workflows de voz. **2026.12.29.3:** Dependabot para as actions (`.github/dependabot.yml`). **Falta:** SRI no Firebase, actions fixadas por sha, versões fixas no pip e `contents: write` só no passo que faz commit. |

## Privacidade e LGPD (11–20)

Pela LGPD (art. 4º, I), o tratamento feito por pessoa natural para fins exclusivamente particulares e não econômicos fica fora da lei. Mesmo assim, o app segue as boas práticas abaixo.

| # | Requisito | Status | Como está / o que falta |
|---|---|---|---|
| 11 | Política de privacidade | ✅ | **2026.12.29.3:** Conta › 🔒 Privacidade › Política de privacidade, em português, dentro do app. |
| 12 | Bases legais | ✅ | Execução do serviço pedido (conta, preferências, jogo); interesse legítimo (segurança e logs de erro); consentimento (Falas +18 e notificações). Está na política. |
| 13 | Minimização | ✅ | A data de nascimento do +18 é conferida e apagada na hora (só `ad18`/`x18`). `players` guarda apelido e aparência, sem e-mail. Logs com `dlogSafe` (e-mail → `[e-mail]`, convite mascarado). No Git, só apelidos. |
| 14 | Finalidades documentadas | ✅ | Tabela "O que / Para quê / Onde fica" na política. Chaves `nba-*` explicadas na seção 3 abaixo. |
| 15 | Gestão de consentimento | ✅ | +18 desligado por padrão, com confirmação de idade. Notificações só com o toque da pessoa. **2026.12.29.3:** registro com data e hora em `nba-cons` (+18, notificações, política lida), mostrado em "Suas escolhas". O consentimento é retirado desligando o +18 em Conta › Som ou as notificações no navegador. |
| 16 | Política de cookies | ✅ | Sem cookies de rastreio ou propaganda. Usa `localStorage`, service worker e o login do Firebase (IndexedDB). Explicado na política. |
| 17 | Direitos dos titulares | ✅ | **2026.12.29.3:** "📦 Baixar meus dados" gera um JSON com conta, `prefs`, `cartas`, `players`, `picks` e as chaves `nba-*` do aparelho. Dentro do Claude, mostra o texto para copiar. A correção é feita no próprio app. |
| 18 | Exclusão de dados | ✅ | **2026.12.29.3:** "🗑️ Apagar meus dados" (site): digitar APAGAR e tocar duas vezes. Apaga `data/users/<uid>/prefs` e `cartas`, `players/<uid>`, `picks/<uid>` e as chaves `nba-*` do aparelho, e sai da conta; as gravações automáticas ficam bloqueadas durante a exclusão (testado: nada é recriado). O e-mail em `allowed/` só o administrador remove. Grupos criados pela pessoa continuam para os amigos. Dentro do Claude: pedido ao administrador. |
| 19 | Retenção | ✅ | Enquanto a conta existir. Logs: 200 no aparelho e 60 na nuvem (buffer circular). Avisos: 40. Missões resgatadas: 8 dias. Exclusão imediata a pedido. Está na política. |
| 20 | Operadores | ✅ | Google Firebase (Auth, Firestore), GitHub (Pages, Actions), Google Fonts, ESPN (o navegador busca os placares direto e a ESPN recebe o IP), Anthropic (artifact). Listados na política. |

## Termos, transparência e consumo (21–30)

| # | Requisito | Status | Como está / o que falta |
|---|---|---|---|
| 21 | Termos de uso | ✅ | Conta › Privacidade › Termos de uso: uso pessoal por convite, convivência, sem vínculo com a NBA, mudanças avisadas. |
| 22 | Transparência de preços | ✅ | 100% gratuito. Moedas, caixas, cartas, tênis e bolas são virtuais, sem valor em dinheiro (nos termos e em Cartas › Regras). |
| 23 | Cobranças | ⚪ | Não há cobrança de nenhum tipo. |
| 24 | Assinaturas | ⚪ | Não há assinatura. |
| 25 | Reembolso | ⚪ | Não há compra real. |
| 26 | Identificação do fornecedor | ✅ | "Projeto pessoal de HMHenri (Henrique)", com contato pelo administrador ou por github.com/HMHenri. Sem nome completo, a pedido da regra do projeto. |
| 27 | Publicidade | ⚪ | Sem anúncios. Os links externos (NBA, ESPN, WhatsApp, GitHub) abrem só se a pessoa tocar. |
| 28 | Depoimentos | ⚪ | O app não mostra depoimentos. |
| 29 | Licenças | 🟡 | Créditos em Conta › Privacidade › Licenças: Firebase (Apache-2.0), flag-icons (MIT), Barlow (OFL), vozes (edge-tts, Kokoro Apache-2.0, Piper MIT, gTTS), Basketball-Reference/ESPN, VoltAgent (MIT). Aviso de marcas da NBA (uso pessoal, não comercial, sem afiliação). **Falta (decisão do dono):** escolher uma licença para o repositório (arquivo `LICENSE`). |
| 30 | Transparência sobre IA | ✅ | Conta › Privacidade › Uso de inteligência artificial: desenvolvimento com o Claude, vozes geradas por TTS, imagens com IA, robôs com regras simples e nenhuma IA chamada em tempo real. |

## Operação, monitoramento e auditoria (31–40)

| # | Requisito | Status | Como está / o que falta |
|---|---|---|---|
| 31 | Backups | 🟡 | Código: Git (GitHub) + cópia na pasta do PC. Banco: o Spark não tem backup automático. **2026.12.29.3:** #admin › "💾 Baixar cópia do banco" (jogadores, palpites, Batalha, grupos e liberados em JSON). **Rotina:** baixar 1 vez por mês e guardar no PC em `NBA no Bolso\backups-banco\`, nunca no GitHub (tem e-mails). A cópia no PC está pendente desde a .17: o computador está desconectado. |
| 32 | Logs seguros | 🟡 | `dlogSafe` antes de gravar e subir; só ids com 6 caracteres, versão, sala e evento. **Decisão do dono:** hoje `picks/<uid>.dl` é lido por todos os liberados. Para deixar só o admin ler, seria preciso mudar para `logs/{uid}`, com regra nova. Com 4 amigos e máscara, o risco é baixo. |
| 33 | Monitoramento | 🟡 | Logs `dlog` (#admin › Copiar logs de todos), alerta `[placar]` no console, e-mail do GitHub quando um workflow falha e secret scanning com push protection ligados no repositório. Checklist mensal na seção 4. |
| 34 | Resposta a incidentes | ✅ | Passo a passo na seção 5. |
| 35 | Notificação de incidentes | ✅ | Seção 5: aviso no app (recompensa de atualização com texto), no grupo do WhatsApp e, se houver risco ou dano relevante, comunicação à ANPD (boa prática do art. 48). |
| 36 | Testes de segurança | 🟡 | 2026.12.29.3, no Playwright com banco simulado: XSS em apelido, grupo e log; limite de cliques; exportar; apagar sem recriação; contas de teste. **Falta:** testes automáticos das regras no emulador do Firebase (o download do emulador é bloqueado no ambiente do Claude) e testes manuais depois de publicar as regras (seção 6). |
| 37 | Revisão de código | ✅ | Antes de cada entrega: `node --check`, testes com 2 contas e o checklist do `seguranca.md` (agora com os 40 pontos), mais o `qa.md`. |
| 38 | Privilégios administrativos | ✅ | Super fixo (não pode ser removido nem rebaixado); ninguém se remove nem tira o próprio perfil. **2026.12.29.3:** só o super cria, promove, rebaixa ou remove administradores, no app e no `firestore.rules` (falta publicar). O #admin só abre com `IS_ADMIN`. |
| 39 | Gestão de vulnerabilidades | 🟡 | Dependabot das actions (mensal). **Decisão do dono:** ligar "Dependabot alerts" e "security updates" em Settings › Code security do GitHub (hoje desligados) e revisar os PRs do Dependabot. |
| 40 | Auditoria de conformidade | ✅ | Quadro na seção 2. |

### Achados extras (fora da lista)

| Achado | Gravidade | Status |
|---|---|---|
| A. `players.groups` aceita qualquer grupo (dá para entrar sem convite) e todos os liberados leem os códigos | Média (baixa na prática: 4 amigos) | 🔴 Decisão: exigiria uma regra que confere o código ligado ao uid. Ficou para depois, porque mexe no fluxo de entrar em grupo e não dá para testar as regras aqui. |
| B. Código de convite em nome de outra pessoa | Baixa | ✅ Regra nova (falta publicar). |
| C. Sem limite de tamanho nas regras; horário do palpite gravado pelo aparelho (dá para trapacear no ranking) | Baixa | 🟡 Limite de apelido e nome de grupo nas regras novas; o horário do palpite fica como está (sem prêmio). |
| D. E-mail do super admin público no código e na documentação | Baixa | Decisão do dono (está aceito hoje). |
| E. CSP inserida por JS (`base-uri` chega tarde; sem `frame-ancestors`) | Baixa | 🟡 Mover a `<meta>` para o `<head>` afetaria o artifact; fica para uma versão com teste no Claude. |
| F. Login funciona em localhost se o domínio estiver autorizado no Firebase | Baixa | Decisão: tirar `localhost` dos domínios autorizados se não usar. |
| G. Workflow de vozes instala pip sem versão com token que pode escrever no repo | Baixa | 🟡 Item 10. |

## 2. Quadro de conformidade

| Pilar | Situação | Observação |
|---|---|---|
| **LGPD** (Lei 13.709/2018) | 🟢 Boas práticas atendidas | Uso particular e não econômico (art. 4º, I). Mesmo assim: política, finalidades, bases, minimização, consentimento, exportar, apagar, retenção e operadores. |
| **Código de Defesa do Consumidor** | ⚪ Fora de escopo, com transparência | Não há relação de consumo: nada é vendido, cobrado ou anunciado. Os termos deixam claro que tudo é gratuito e virtual. |
| **Marco Civil da Internet** (Lei 12.965/2014) | 🟢 Princípios respeitados | Privacidade, proteção de dados, segurança e transparência. A guarda de registros de acesso (art. 15) vale para provedores com fins econômicos, o que não é o caso. Os logs são só de diagnóstico, curtos e com máscara. |
| **Políticas internas** | 🟢 Definidas | Agentes `seguranca`, `qa`, `tech-lead`, `docs/ROTINAS.md`, este documento e as regras do projeto: nada de dado pessoal no Git, diferença 0 entre artifact e GitHub, nunca perder dado salvo. |

## 3. Chaves e coleções (finalidade)

- **Nuvem:**
  - `allowed/{email}`: lista de acesso (`by`, `at`, `role`).
  - `data/users/{uid}/prefs`: Meu jogador, Meu time, visual, som e dicas.
  - `data/users/{uid}/cartas`: cartas, moedas, caixas e missões.
  - `players/{uid}`: apelido, aparência, time, grupos, online e voz.
  - `picks/{uid}`: palpites (`r`), assistidos (`w`), primeiras vezes (`x`), Batalha (`bt`, `bh`), logs (`dl`).
  - `groups/{gid}`: nome, dono e códigos.
- **Aparelho (`localStorage`):** cópias de reserva das mesmas escolhas (`nba-fav`, `nba-skin`, `nba-jname`, `nba-face`, `nba-snd`, `nba-theme`…), progresso local (`nba-cards`, `nba-exp`, `nba-watch`, `nba-dayact`), avisos (`nba-ntf`), logs (`nba-dlog`), consentimentos (`nba-cons`), controle de versão e guias (`nba-ver`, `nba-tour`, `nba-help`) e Modo Teste (`nba-testmode`, prefixo `teste:`).

## 4. Monitoramento (checklist mensal, 10 minutos)

1. **Firebase Console › Authentication:** conferir os usuários (só os amigos convidados).
2. **Firebase Console › Firestore › Uso:** nada fora do normal em leituras e gravações.
3. **Firestore › Regras:** a versão publicada é igual ao `firestore.rules`.
4. **GitHub › Security:** ver alertas de segredo e PRs do Dependabot; aplicar os que forem só versão de action.
5. **#admin:** baixar a cópia do banco e guardar no PC; olhar os logs de todos.
6. **#admin › Liberar e convidar:** remover quem não usa mais.

## 5. Resposta e notificação de incidentes

1. **Conter:** no #admin, remover o e-mail suspeito de "Com acesso". Se for grave, no Firebase Console › Authentication, desativar o usuário. Se a falha for nas regras, publicar regras fechadas (`allow read, write: if isSuper();`) até corrigir.
2. **Entender:** baixar a cópia do banco e os logs de todos (#admin); conferir o histórico do Git e do Firebase.
3. **Corrigir:** nova versão do app (artifact + GitHub, diferença 0) e/ou novas regras publicadas.
4. **Avisar em até 2 dias:** mensagem no grupo do WhatsApp e aviso no app (entrada nova em `UPREW` com texto), dizendo o que aconteceu, quais dados foram afetados, o que foi feito e o que cada um deve fazer (por exemplo, revisar o acesso da conta Google). Se houver risco ou dano relevante a alguém, comunicar também à ANPD, como boa prática (LGPD, art. 48).
5. **Registrar:** item no `CHANGELOG.md` e no documento do projeto, e uma lição neste arquivo.

## 6. Pendências que dependem do dono

1. **Publicar as regras novas:** copiar todo o conteúdo de `firestore.rules`, colar em Firebase Console › Firestore › Regras e clicar em Publicar. Depois, testar:
   - um usuário comum entra, palpita e joga a Batalha;
   - um convite de grupo funciona;
   - um admin comum (se houver) não consegue criar outro admin.
2. Restringir a apiKey por domínio no Google Cloud Console e, se quiser, ligar o App Check.
3. Ligar Dependabot alerts e security updates no GitHub (Settings › Code security).
4. Escolher a licença do repositório (`LICENSE`).
5. Decidir sobre os logs visíveis a todos (item 32) e a regra de entrada em grupo (achado A).
6. Repositório privado + Firebase Hosting (deixaria `data/falas18.json` e `data/apelidos.json` fora do público). Hoje esses arquivos não têm dado pessoal.
7. Tirar `localhost` dos domínios autorizados do Firebase Auth, se não usar.
8. Reconectar o PC para a cópia de segurança (pendente desde a 2026.12.28.17).

## 7. Bateria de 14 ataques (2026.12.29.6)

Executada com o agente `seguranca` (checklist) e testes no Playwright (`t11.py`, banco simulado com 2 contas). Cada linha traz o resultado, a evidência e a proteção.
Status: **Passou** · **Corrigido** (corrigido nesta versão e testado de novo) · **Pendente dono** (depende de configuração que só o dono faz) · **N/A justificado**.

| # | Ataque | Status | Evidência | Proteção |
|---|---|---|---|---|
| 1 | Script no nome (XSS armazenado/refletido) | **Passou** | Apelido, nome de grupo e log com `<img src=x onerror>` e `<script>`, abertos em Basketball Friends, Amigos, #admin, Batalha e Tabela: nada executou (`window.__xss` = 0). | `esc()` em tudo que vem de outra pessoa, da ESPN ou de `data/*.json`; `safeUrl()` nos links; CSP `object-src 'none'; base-uri 'self'; form-action 'self'`. Não existe "nome de sala" livre (só código de 6 caracteres). |
| 2 | Trocar o ID na URL (IDOR) | **Passou** | O endereço só aceita `#convite=<8>` e `#batalha=<6>` (A–Z/0–9). Trocar o código só abre o que a pessoa já poderia ver como convidada. `localStorage` mexe só no próprio aparelho. | Regras: `data/users/{uid}` só o dono lê e grava; `players`/`picks`/`groups` são lidos por todos os liberados (é o jogo entre amigos), mas só o dono grava o próprio. |
| 3 | Abrir `#admin` | **Passou** (interface) / **Pendente dono** (regras novas) | Sem `IS_ADMIN`, o `route()` manda para Jogos. Forçar `IS_ADMIN` pelo console mostra a tela, mas gravar em `allowed/` é recusado pelas regras. | `isAdmin()`/`isSuper()` nas regras. A gestão de administradores só pelo super está no `firestore.rules` de 2026.12.29.3, que ainda precisa ser publicado. |
| 4 | API key no navegador | **Passou** / **Pendente dono** | Varredura de todo o histórico do Git: a única chave é a `apiKey` web do Firebase (`AIza…`), que é pública por natureza. Nenhuma chave privada, service account, token do GitHub, AWS ou Slack. O secret scanning com push protection do GitHub está ligado. | Pendente: restringir a `apiKey` ao domínio `hmhenri.github.io` no Google Cloud Console e, se quiser, ligar o App Check. |
| 5 | Prompt injection na IA | **N/A justificado** | O app não chama nenhuma IA/LLM: nada do que a pessoa digita vai para um modelo. As vozes são pré-gravadas. | Se um dia houver IA, aplicar entrada tratada como dado, limite de tamanho e o plugin omniout (seção 10 do documento do projeto). |
| 6 | Virar admin no cadastro (mass assignment) | **Corrigido** (regra) / **Pendente dono** (publicar) | Privilégio vem só de `allowed/{email}.role`, que só admin grava; campos como `admin:true` em `players`/`picks` são ignorados pelo app. **Achado:** qualquer liberado podia gravar `picks/<si>.appCfg` ou `.somCfg` com `by:'admin'` e mudar o som ou as cartas ampliadas de todos. | `firestore.rules` 2026.12.29.6: `appCfg` e `somCfg` em `picks` só podem ser criados ou mudados por administrador. Falta publicar. |
| 7 | Editar o preço (manipular custo no cliente) | **N/A dinheiro** / risco aceito | Não há dinheiro real. Preços e multiplicador (`btMult`) são constantes do app. Quem muda pelo DevTools altera só as próprias moedas ou cartas (no aparelho ou no próprio `data/users/<uid>/cartas`), nunca as dos outros. | Regras impedem gravar no documento de outra pessoa. Para travar a economia no servidor seria preciso um backend (Cloud Functions, fora do plano Spark). Com 4 amigos e sem prêmio, o risco é aceito. |
| 8 | Fingir pagamento / recompensa | **N/A dinheiro** / **Passou** (regras do app) | Diárias: 8 tentativas seguidas abriram só as 4 do dia (`[4 → 0]`). `UPREW` só uma vez por id. Vitória e fichas da Batalha são recalculadas por todos pela semente (`btSim`), e as apostas são limitadas a 0–3 e ao estoque. | `DAILY_N`, `CARDS.rw[id]`, `btSim` com limites. Como em 7, quem forjar o próprio documento só engana o próprio placar (sem prêmio real). |
| 9 | Cupom usado 100 vezes (resgate repetido/corrida) | **Passou** | `upRewCheck()` chamado 5× em paralelo: moedas iguais antes e depois (`CARDS.rw` marca antes de somar). | Idempotência por id, `rlOk` nas ações que gravam, diária por dia (`CARDS.dn`). |
| 10 | Pedir −1 item (negativo, zero, NaN, Infinity) | **Corrigido** | Antes, `openMany('comum',-1)` virava 1 caixa. Agora −1, 0, NaN, Infinity e texto são recusados ("Quantidade inválida") e números enormes ficam no máximo de 50. Apostas: `btSim` usa `max(0, min(3, estoque, floor(x)))`. Sliders do #admin limitados a 0–100%. | Validação de inteiro positivo em `openMany`; limites já existentes em apostas e volumes. |
| 11 | Chutar código (força bruta/enumeração) | **Passou** | Login só pelo Google (Firebase Auth tem a própria proteção). 20 códigos de sala seguidos: 19 bloqueados pelo limite (`rlOk('entrar', 1 s, 12/min)`). Código de sala: 32⁶ ≈ 1 bilhão de combinações. Código de grupo: 8 caracteres e também limitado (`rlOk('codigo')`). | `rlOk` + códigos longos + entrar em sala não dá acesso a dados privados. |
| 12 | SQL/NoSQL injection | **N/A para SQL** / **Passou** (Firestore) | Não há SQL. `#batalha=../../ab` não abre sala nenhuma: os códigos são limpos para A–Z/0–9 antes de virar caminho ou chave. E-mail com `/` é recusado em `adAdd`. O `bt` da Batalha é gravado inteiro (`put`), sem mesclar campos de outra sala. | Regex nos códigos, ids de grupo gerados pelo app, `btSave` com `put` e `btRoomClean`. |
| 13 | `.env` no Git | **Passou** | Histórico inteiro (207 commits): nenhum `.env`, chave privada ou token. E-mails: só o do super admin (aceito) e o exemplo `amigo@gmail.com`. Nenhuma data de nascimento de usuário (só a dos jogadores da NBA, dado público). | `.gitignore` agora cobre `.env*`, `*.pem`, `*.key`, service accounts e as cópias do banco e dos dados pessoais. Secret scanning + push protection ligados no GitHub. |
| 14 | Upload que não é foto | **N/A justificado** | O app não tem nenhum campo de upload (`input type=file`) nem leitura de arquivos (`FileReader`). As imagens vêm do próprio repositório. "Baixar meus dados" e "Baixar cópia do banco" só exportam. | Se um dia houver upload: conferir extensão, tipo MIME, tamanho e assinatura do arquivo, recusar SVG/HTML e redimensionar no navegador. |

**Pendências do dono (atualizadas):**
1. Publicar o `firestore.rules` (versão 2026.12.29.6: administradores, apelido/grupo e agora `appCfg`/`somCfg` só por admin).
2. Restringir a `apiKey` e, se quiser, ligar o App Check.
3. Ligar Dependabot alerts e security updates no GitHub.
