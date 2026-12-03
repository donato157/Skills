# Biblioteca de skills — Roblox + Blender

Biblioteca privada de referência para o desenvolvimento do jogo multiplayer de super-heróis no Roblox, com Blender 3.3.21 como alvo de compatibilidade.

## Por onde começar

- [Instruções do projeto](PROJECT-INSTRUCTIONS.md) e [AGENTS.md](AGENTS.md): regras de trabalho e seleção de skills.
- [Roteador](SKILLS-ROUTER.md): escolha a menor combinação de skills que resolve cada tarefa.
- [Catálogo](SKILLS-CATALOG.md): catálogo planejado da biblioteca integrada.
- [Status real dos arquivos](REPOSITORY-STATUS.md): inventário, pendências e limites de validação.
- [Compatibilidade Blender 3.3](BLENDER-3.3-COMPATIBILITY.md): leitura obrigatória antes de executar código no Blender.

## Organização

| Pasta | Finalidade |
| --- | --- |
| [sources/roblox/technical](sources/roblox/technical) | Skills técnicas canônicas de Roblox/Luau com referências. |
| [sources/roblox/production](sources/roblox/production) | Design, produção, combate, QA, UX e lançamento. |
| [sources/roblox/assistant-format](sources/roblox/assistant-format) | Edição consolidada de consulta; não são skills extras. |
| [sources/blender/blender-skills](sources/blender/blender-skills) | Pacote especializado original para Blender 5.2+/5.3; não executar scripts diretamente em 3.3. |
| [sources/blender/blender-agent-skills](sources/blender/blender-agent-skills) | Cinco workflows adicionais de Blender, sujeitos a verificação. |
| [sources/gamedev](sources/gamedev) | Princípios de game design independentes de engine. |
| [CHATGPT-SOURCES](CHATGPT-SOURCES) | Documentos consolidados para consulta no ChatGPT. |
| [codex](codex) | Instruções, instalador e pasta de skills opcionais. |
| [licenses](licenses) | Licenças e atribuições das fontes. |
| [tools](tools) | Ferramentas de inspeção e compatibilidade. |

A edição original dos pacotes foi preservada. Apenas duplicatas comprovadas foram removidas, com seus conteúdos equivalentes mantidos na localização canônica. As fontes originais não substituem as regras do projeto. A pasta curada `codex/.agents/skills/` contém as 114 skills do projeto, incluindo adaptadores Blender 3.3. O instalador está disponível em `codex/install.ps1`; consulte o status e não execute scripts upstream de Blender 5.x diretamente em 3.3.
