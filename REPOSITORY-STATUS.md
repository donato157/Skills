# Estado da biblioteca no GitHub

Inventário atualizado em 03/12/2026. A biblioteca integrada v1.0 foi comparada com o ZIP original e completada.

| Categoria | Skills distintas |
| --- | ---: |
| Roblox técnico | 23 |
| Roblox produção | 39 |
| Roblox setup opcional (Claude) | 1 |
| Blender especialista, originais 5.2+/5.3 | 28 |
| Blender workflows adicionais | 5 |
| GameDev cross-engine | 16 |
| Skills personalizadas do projeto | 3 |
| Total distinto (incluindo Claude opcional) | 115 |

- 114 pastas curadas em `codex/.agents/skills/` (332 arquivos).
- 112 pastas distintas nos pacotes-fonte e opcional; 23 documentos Assistant de consulta, não skills adicionais.
- 683 arquivos após a organização; o ZIP original tinha 686. Seis arquivos duplicados de setup Claude foram preservados em `codex/optional/claude-only/setup-roblox-skills/` e o AGENTS original de Blender foi renomeado para `UPSTREAM-AGENTS.md`. Três novos documentos foram adicionados: AGENTS de projeto, status e checklist de upload.
- Todos os arquivos de origem necessários identificados no ZIP estão presentes ou preservados em local equivalente. As cópias curadas do Codex são intencionais e separadas das fontes.

## Compatibilidade e testes

O pacote Blender original exige 5.2 LTS+ (verificado pelo autor em 5.3); os adaptadores do projeto impõem as regras de Blender 3.3. Nenhum código do Blender foi portado ou executado no Blender 3.3 durante a organização da biblioteca. Use `BLENDER-3.3-COMPATIBILITY.md` antes de qualquer execução, e valide o runtime real. A presença das skills não prova que cada script funciona na versão alvo.

O instalador `codex/install.ps1` agora possui a pasta que espera; a execução do instalador e o carregamento das skills em um projeto real não foram testados nesta organização.

## Duplicidades e estrutura

- A versão canônica de `roblox-game-systems` está em `sources/roblox/technical/skills/roblox-game-systems/` (com referências completas); a cópia curada Codex é intencional.
- Os seis arquivos de setup Claude são mantidos em `codex/optional/claude-only/`, fora da descoberta ativa.
- Documentos consolidados, licenças upstream e cópias curadas foram preservados por finalidade. Não carregar simultaneamente fontes equivalentes como skills distintas.


## Atualização da documentação pública — 13/12/2026

- Conferência da árvore Git: 114 arquivos `SKILL.md` instaláveis em `codex/.agents/skills/` e 683 arquivos antes desta atualização.
- README reorganizado para consulta direta no Codex, instalação opcional e orientação em português e inglês.
- Licença MIT do pacote técnico EL4CTEO Roblox recuperada do repositório upstream e adicionada em `licenses/LICENSE-EL4CTEO-ROBLOX.txt` (684 arquivos após a inclusão).
- Nenhuma pasta de skill foi movida ou removida. A validação prática do instalador e dos runtimes permanece pendente.
