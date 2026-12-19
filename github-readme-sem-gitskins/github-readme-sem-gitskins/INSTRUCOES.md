# README do GitHub sem GitSkins

Esta pasta contém uma versão completa do perfil usando apenas arquivos do próprio repositório.

## O que copiar para `gust-diac/gust-diac`

Copie estes itens para a raiz do repositório do perfil:

- `README.md`
- `assets/`
- `scripts/update_profile.py`
- `.github/workflows/update-profile.yml`

Não copie este arquivo `INSTRUCOES.md` se você não quiser ele no perfil.

## Como funciona

- `README.md` contém todo o conteúdo completo do perfil.
- `assets/` contém os SVGs animados em tema claro e escuro.
- `scripts/update_profile.py` gera os cards de header, foco, estatísticas, linguagens, projetos, contribuições e footer.
- `.github/workflows/update-profile.yml` roda todos os dias e também pode ser executado manualmente na aba **Actions**.
- O workflow usa o token automático do GitHub para buscar repositórios, linguagens, seguidores, estrelas e calendário de contribuições.
- Se algum dado mudar, o workflow faz commit apenas dos SVGs atualizados.

## Primeiro uso

1. Faça commit dos arquivos no repositório `gust-diac/gust-diac`.
2. Abra a aba **Actions** do repositório.
3. Selecione **Update profile cards**.
4. Clique em **Run workflow**.
5. Aguarde terminar e recarregue seu perfil.

## Atualizar manualmente no computador

Sem internet, usando os dados iniciais:

```bash
python scripts/update_profile.py --offline-sample --output assets
```

Com dados atuais do GitHub:

```bash
python scripts/update_profile.py --username gust-diac --output assets
```

Para o calendário de contribuições fora do GitHub Actions, defina `GITHUB_TOKEN` no ambiente antes de rodar. Nunca coloque o token dentro do código ou do README.

## Personalizar

- Textos e seções: edite `README.md`.
- Cores, animações e layout dos cards: edite as funções em `scripts/update_profile.py` e rode o script novamente.
- Projetos preferidos: altere a lista `preferred` dentro de `fetch_github`.
- Horário da atualização: altere o cron em `.github/workflows/update-profile.yml`.
