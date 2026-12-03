# Pet Shop – Banho e Tosa

Projeto final desenvolvido para a disciplina **Análise e Projeto de Sistemas** (IFPI – Campus Teresina Central), ministrada pela professora **Aline Leal**.

**Autor:** Daniel Alves Nunes Leite

## Teste rápido no navegador

Você pode testar todas as funcionalidades do sistema diretamente no navegador abrindo o arquivo `index.html` ou acessando o GitHub Pages:

- **Versão web de teste:** https://daniel-leite-hub.github.io/petshop-banho-tosa/

## Sobre o sistema

Aplicação em **Python 3 + Tkinter** (com versão web equivalente em `index.html` para testes rápidos) para controle de atendimentos de um pet shop de banho e tosa. O sistema implementa:

- **Autenticação de atendentes (UC01):** tela de login com validação de credenciais e controle de sessão.
- **Registro de atendimentos (UC02):** cadastro do tutor e de um ou mais animais com porte (*Pequeno*, *Médio* ou *Grande*) e serviço (*Banho*, *Tosa*, *Hidratação* ou *Pacote Completo*), com preço automático por porte e persistência local (`atendimentos.json` no desktop / `localStorage` na web).
- **Histórico detalhado (UC03):** consulta aos atendimentos registrados com visualização dos animais e serviços de cada registro.
- **Relatório de faturamento e estatísticas do dia (UC04):** consolidação de atendimentos, animais atendidos, faturamento bruto, descontos concedidos, faturamento líquido, ticket médio, serviço mais procurado e distribuição por serviço e por porte.
- **Regras adicionais de negócio:** desconto progressivo por quantidade de animais distintos (`2` → 5%, `3` → 10%, `4+` → 15%) e cálculo automático do horário previsto de retirada conforme a duração de cada serviço por porte.

## Estrutura do projeto

```text
petshop_banho_tosa/
├── main.py                                # Ponto de entrada da aplicação desktop (Tkinter)
├── models.py                              # Classes de domínio e regras de negócio
├── sistema.py                             # Controlador, persistência JSON e relatório diário
├── gui.py                                 # Interface gráfica desktop (Login, Principal, Histórico e Relatório)
├── tests.py                               # Testes unitários (unittest)
├── index.html                             # Versão web interativa para testes no navegador
├── diagramas/                             # Fontes PlantUML (.puml)
│   ├── casos_de_uso.puml
│   ├── diagrama_classes.puml
│   ├── sequencia_uc01_login.puml
│   ├── sequencia_uc02_registrar.puml
│   ├── sequencia_uc03_consultar.puml
│   └── sequencia_uc04_relatorio.puml
└── capturas/                              # Capturas de tela do sistema em execução
    ├── tela_login.png
    ├── tela_principal.png
    ├── tela_historico.png
    └── tela_relatorio.png
```

## Como executar localmente

### Versão Desktop (Python + Tkinter)
Requisitos: **Python 3.10+** (usa apenas a biblioteca padrão).

```bash
python main.py
```

### Versão Web (HTML)
Basta abrir o arquivo `index.html` em qualquer navegador moderno (ou acessar o link do GitHub Pages acima).

### Credenciais padrão

| Usuário | Senha | Nome |
| :--- | :--- | :--- |
| `admin` | `1234` | Daniel Alves |
| `atendente` | `pet123` | Atendente Padrão |

### Executar os testes unitários

```bash
python -m unittest tests.py -v
```

## Telas do sistema

### Login (UC01)
![Tela de Login](capturas/tela_login.png)

### Registro de Atendimento (UC02)
![Tela Principal](capturas/tela_principal.png)

### Histórico de Atendimentos (UC03)
![Janela de Histórico](capturas/tela_historico.png)

### Relatório de Faturamento e Estatísticas do Dia (UC04)
![Janela de Relatório](capturas/tela_relatorio.png)
