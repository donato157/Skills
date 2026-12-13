# Roblox + Blender Skills Library

Biblioteca integrada de skills para desenvolvimento de jogos com assistência de IA, organizada principalmente para o **Codex**. Reúne referências técnicas de Roblox/Luau, workflows de produção, criação de assets no Blender e disciplinas de game design em uma estrutura única.

**114 skills curadas · Roblox Studio · Blender 3.3 · Windows/PowerShell · ChatGPT**

[Começar](#como-usar-com-o-codex) · [Catálogo](SKILLS-CATALOG.md) · [Roteador](SKILLS-ROUTER.md) · [English quick start](#english-quick-start) · [Créditos](#créditos-e-licenças)

## O que este projeto oferece

- Uma coleção de skills de diferentes autores, com fontes originais preservadas.
- Um fluxo de seleção por tarefa: o agente consulta apenas as skills relevantes, em vez de carregar toda a biblioteca de uma vez.
- Instruções de implementação, inspeção, segurança e testes para evitar regressões em projetos existentes.
- Adaptadores e regras de compatibilidade para Blender 3.3, sem assumir que scripts de versões recentes funcionarão automaticamente.
- Uma edição consolidada para consulta no ChatGPT, separada das skills instaláveis.

| Área | Skills instaláveis |
| --- | ---: |
| Roblox — implementação técnica | 23 |
| Roblox — produção e workflows | 39 |
| Blender — especialidades | 28 |
| Blender — workflows adicionais | 5 |
| Game design e workflows cross-engine | 16 |
| Skills personalizadas de integração | 3 |
| **Total** | **114** |

O setup opcional específico de Claude e os 23 documentos de consulta para ChatGPT não são contados como skills adicionais do Codex.

## Como usar com o Codex

### 1. Consultar a biblioteca diretamente (sem instalar skills)

Abra este repositório no Codex, ou disponibilize uma cópia local ao agente. Ao iniciar uma tarefa, indique onde está a biblioteca e peça que o agente utilize este README, as instruções e o roteador.

Exemplo de prompt:

> Antes de modificar o projeto, leia o README.md e AGENTS.md da biblioteca Skills, consulte as seções relevantes de SKILLS-ROUTER.md e abra somente os SKILL.md necessários em codex/.agents/skills/. Inspecione o projeto antes de editar, preserve os sistemas existentes e reporte os testes realmente executados.

O README é o ponto de entrada; o [AGENTS.md](AGENTS.md) define as regras do agente, o [roteador](SKILLS-ROUTER.md) orienta a escolha e o [catálogo](SKILLS-CATALOG.md) permite localizar as skills. Não é necessário criar uma nova skill só para ler esta documentação.

Abrir uma URL em um chat não instala as skills automaticamente: o agente precisa ter acesso aos arquivos.

### 2. Instalar em um projeto do Codex (opcional)

Com Git, PowerShell e uma pasta de projeto existente, execute a partir de um diretório de sua preferência:

```powershell
git clone https://github.com/donato157/Skills.git
cd Skills
.\codex\install.ps1 -ProjectRoot "C:\caminho\do\seu\projeto"
```

Substitua o caminho pelo do seu projeto. O [instalador](codex/install.ps1) copia as skills para `.agents/skills/` no projeto e inclui o AGENTS.md, o roteador, o catálogo e o guia Blender 3.3. Arquivos ou pastas de skills que já existem são preservados. Se houver um AGENTS.md próprio, integre as instruções de `codex/AGENTS.md` manualmente.

Reabra o Codex e confirme a descoberta das skills. A instalação pode ser inspecionada sem executar código dos pacotes upstream.

## Como o agente escolhe o que ler

| Tarefa | Skill principal de exemplo |
| --- | --- |
| Combate, combos e habilidades | `roblox-combat-systems` |
| Gameplay e sistemas gerais | `roblox-game-systems` |
| Networking e remotes | `roblox-networking` |
| Segurança e validação | `roblox-security` |
| HUD e menus | `roblox-game-ux` |
| Animação e rigging | `blender-animation` ou `roblox-characters-animation` |
| Exportação de assets | `blender-export-pipelines` |
| Testes no Roblox Studio | `roblox-testing` |

Consulte o roteador para escolher referências adicionais apenas quando necessário. Para tarefas com Blender 3.3, aplique sempre as regras de compatibilidade e confirme o runtime antes de executar scripts.

## Estrutura do repositório

| Caminho | Finalidade |
| --- | --- |
| [codex/.agents/skills/](codex/.agents/skills/) | Biblioteca curada de 114 skills para o Codex |
| [codex/](codex/) | Instalador, instruções para o projeto e setup opcional |
| [sources/roblox/technical/](sources/roblox/technical/) | Referências técnicas canônicas de Roblox/Luau |
| [sources/roblox/production/](sources/roblox/production/) | Design, combate, produção, QA, UX e lançamento |
| [sources/roblox/assistant-format/](sources/roblox/assistant-format/) | Edição consolidada de consulta, não skills extras |
| [sources/blender/](sources/blender/) | Pacotes originais e workflows especializados |
| [sources/gamedev/](sources/gamedev/) | Princípios de game design independentes de engine |
| [CHATGPT-SOURCES/](CHATGPT-SOURCES/) | Documentos consolidados para consulta no ChatGPT |
| [licenses/](licenses/) | Licenças e avisos dos autores originais |
| [tools/](tools/) | Ferramentas de inspeção e compatibilidade |

### Documentação

- [AGENTS.md](AGENTS.md) e [PROJECT-INSTRUCTIONS.md](PROJECT-INSTRUCTIONS.md): regras de trabalho.
- [SKILLS-ROUTER.md](SKILLS-ROUTER.md): seleção de skills por objetivo.
- [SKILLS-CATALOG.md](SKILLS-CATALOG.md): catálogo detalhado.
- [BLENDER-3.3-COMPATIBILITY.md](BLENDER-3.3-COMPATIBILITY.md): compatibilidade obrigatória para Blender.
- [REPOSITORY-STATUS.md](REPOSITORY-STATUS.md) e [AUDIT-REPORT.md](AUDIT-REPORT.md): inventário histórico e limites de validação.
- [SOURCE-PROVENANCE.md](SOURCE-PROVENANCE.md): procedência e atribuição dos pacotes.
- [manifest.json](manifest.json): manifesto da biblioteca.

## Compatibilidade e limites

A biblioteca foi organizada a partir de um projeto Roblox com Blender 3.3.21 como versão-alvo. Ela pode servir de referência para outros projetos, mas revise as instruções específicas do seu projeto.

- O pacote Blender especialista upstream requer Blender 5.2 LTS+ e informa validação em 5.3. Não execute seus scripts diretamente no Blender 3.3.
- Os adaptadores orientam a inspeção e a adaptação; não garantem que todos os scripts estejam portados.
- O instalador ainda precisa de validação em um projeto Codex real, e a integração com Blender/Roblox Studio exige ferramentas disponíveis e configuradas pelo usuário.
- As skills são instruções e referências, não um plugin que concede automaticamente acesso ao Studio ou Blender.

## Créditos e licenças

Esta biblioteca é uma **integração e curadoria**, não uma reivindicação de autoria sobre todas as skills. As contribuições do mantenedor incluem a organização, seleção, roteamento, instruções de projeto e adaptação de compatibilidade.

Fontes principais:

- [EL4CTEO/roblox-skills](https://github.com/EL4CTEO/roblox-skills) — Roblox técnico (MIT) e edição de referência derivada.
- [AshExplained/roblox-skills](https://github.com/AshExplained/roblox-skills) — produção e workflows (MIT).
- [EL4CTEO/blender-skills](https://github.com/EL4CTEO/blender-skills) — Blender especialista (MIT).
- [blender-agent-skills](sources/blender/blender-agent-skills/) — workflows adicionais (MIT).
- [gamedev-skills/awesome-gamedev-agent-skills](https://github.com/gamedev-skills/awesome-gamedev-agent-skills) — design e workflows cross-engine (Apache-2.0).

Veja as [licenças preservadas](licenses/) e a [procedência detalhada](SOURCE-PROVENANCE.md). Cada componente upstream mantém sua licença e autoria; não se presume uma licença única para todo o conteúdo.

## Contribuições

Correções de documentação, compatibilidade e roteamento são bem-vindas. Ao sugerir uma alteração, indique a skill afetada, a versão da ferramenta, a fonte original e os testes realizados. Preserve avisos de copyright e mantenha a separação entre fontes e adaptações.

## English quick start

An integrated, community-source skill collection for AI-assisted Roblox and Blender game development, maintained by [donato157](https://github.com/donato157). It includes 114 curated Codex skill folders, task-based routing, project instructions and Blender 3.3 compatibility guidance.

- **Without installation:** give Codex access to this repository and tell it to read this README, [AGENTS.md](AGENTS.md), and the relevant parts of [SKILLS-ROUTER.md](SKILLS-ROUTER.md). Load only the matching skill files from [codex/.agents/skills/](codex/.agents/skills/).
- **Optional installation:** clone the repository and run `codex/install.ps1 -ProjectRoot "C:\path\to\your\project"` in PowerShell. Existing skills and project instructions are preserved; merge instructions manually if needed.
- **Blender 3.3:** consult the [compatibility guide](BLENDER-3.3-COMPATIBILITY.md) before running any scripts. Upstream 5.2+/5.3 scripts are not assumed to work on 3.3.
- **Credits and validation:** see [source provenance](SOURCE-PROVENANCE.md), [licenses](licenses/) and [repository status](REPOSITORY-STATUS.md). The original authors retain their attribution; runtime and installer validation are still pending.

Independent community project; not an official product of OpenAI, Roblox or Blender.
