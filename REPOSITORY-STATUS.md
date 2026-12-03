# Estado da biblioteca no GitHub

Inventário realizado em 03/12/2026 sobre a base `91d3acc4df392e5716af927e55393ed278d82962` (uploads em andamento).

| Categoria | SKILL.md disponíveis nesta base |
| --- | ---: |
| Roblox técnico | 23 |
| Roblox produção | 39 |
| Roblox setup opcional (Claude) | 1 |
| Blender especialista — originais 5.2+/5.3 | 28 |
| Blender workflows adicionais — originais | 5 |
| GameDev cross-engine | 16 |
| Total distinto | 112 |

A edição Assistant contém 23 documentos adicionais de consulta, não 23 skills novas. O catálogo e a auditoria anteriores descrevem a biblioteca integrada planejada (114 pastas curadas); não devem ser confundidos com os arquivos realmente enviados ao GitHub.

## Pendências de upload e validação

- As 28 skills especialistas do Blender foram localizadas; a completude de cada referência, script e asset ainda deve ser conferida.
- A pasta curada `codex/.agents/skills/`, incluindo os adaptadores Blender 3.3 e as três skills personalizadas, ainda não foi localizada. Não execute o instalador antes de enviá-la.
- O pacote Blender original declara 5.2 LTS+ e 5.3. Nenhum script foi portado ou executado no Blender 3.3 durante esta organização. Consulte o guia de compatibilidade e faça um teste real antes de executar código.
- O pacote Blender pode ainda não incluir todos os assets, referências e ferramentas upstream; não declarar instalação completa com base apenas no número de SKILL.md.

## Duplicidades tratadas

- `skills/roblox-game-systems/SKILL.md`: conteúdo equivalente (diferença apenas na quebra de linha final); a versão canônica em `sources/roblox/technical/skills/roblox-game-systems/` contém as referências.
- `production/setup-roblox-skills/`: seis arquivos idênticos aos do pacote opcional, mantidos em `codex/optional/claude-only/setup-roblox-skills/`. Links diretos no README de produção foram atualizados.
- Documentos consolidados em `CHATGPT-SOURCES/` e licenças junto às respectivas fontes foram preservados de propósito, embora parte do conteúdo se repita.

## Validação

Organização por arquivos e caminhos, sem alterar a lógica das skills ou testar Roblox/Blender. O Git mantém a versão anterior de todos os arquivos no histórico.
