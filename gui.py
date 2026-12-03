import tkinter as tk
from datetime import date
from tkinter import messagebox, ttk
from typing import List, Optional, Tuple

from models import Animal, Atendimento, Porte, Servico, TipoServico
from sistema import SistemaPetShop


def formatar_moeda(valor: float) -> str:
    return f"R$ {valor:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")


def centralizar_janela(janela: tk.Misc, largura: Optional[int] = None, altura: Optional[int] = None) -> None:
    janela.update_idletasks()
    w = largura or janela.winfo_reqwidth()
    h = altura or janela.winfo_reqheight()
    x = max(0, (janela.winfo_screenwidth() - w) // 2)
    y = max(0, (janela.winfo_screenheight() - h) // 2)
    janela.geometry(f"{w}x{h}+{x}+{y}")


class TelaLogin(tk.Toplevel):
    """Tela de autenticação do atendente."""

    def __init__(self, master: tk.Tk, sistema: SistemaPetShop, on_sucesso) -> None:
        super().__init__(master)
        self.sistema = sistema
        self.on_sucesso = on_sucesso

        self.title("Pet Shop - Banho e Tosa | Login")
        self.resizable(False, False)
        self.protocol("WM_DELETE_WINDOW", master.destroy)

        container = ttk.Frame(self, padding=24)
        container.grid(row=0, column=0, sticky="nsew")

        ttk.Label(
            container,
            text="Pet Shop - Banho e Tosa",
            font=("Segoe UI", 14, "bold"),
        ).grid(row=0, column=0, columnspan=2, pady=(0, 4))

        ttk.Label(
            container,
            text="Acesso restrito aos atendentes",
            font=("Segoe UI", 9),
            foreground="#555555",
        ).grid(row=1, column=0, columnspan=2, pady=(0, 16))

        ttk.Label(container, text="Usuário:").grid(row=2, column=0, sticky="w", pady=4)
        self.entry_usuario = ttk.Entry(container, width=28)
        self.entry_usuario.grid(row=2, column=1, pady=4, padx=(8, 0))

        ttk.Label(container, text="Senha:").grid(row=3, column=0, sticky="w", pady=4)
        self.entry_senha = ttk.Entry(container, width=28, show="*")
        self.entry_senha.grid(row=3, column=1, pady=4, padx=(8, 0))

        self.btn_entrar = ttk.Button(container, text="Entrar", command=self._fazer_login)
        self.btn_entrar.grid(row=4, column=0, columnspan=2, sticky="ew", pady=(14, 8))

        ttk.Label(
            container,
            text="Acesso padrão: admin / 1234",
            font=("Segoe UI", 8),
            foreground="#666666",
        ).grid(row=5, column=0, columnspan=2)

        self.entry_usuario.focus_set()
        self.bind("<Return>", lambda _e: self._fazer_login())
        centralizar_janela(self)

    def _fazer_login(self) -> None:
        usuario = self.entry_usuario.get()
        senha = self.entry_senha.get()

        if not usuario.strip() or not senha:
            messagebox.showwarning("Atenção", "Preencha usuário e senha.", parent=self)
            return

        atendente = self.sistema.autenticar(usuario, senha)
        if atendente is None:
            messagebox.showerror("Erro de Autenticação", "Usuário ou senha inválidos.", parent=self)
            self.entry_senha.delete(0, tk.END)
            self.entry_senha.focus_set()
            return

        self.destroy()
        self.on_sucesso()


class JanelaHistorico(tk.Toplevel):
    """Janela para consulta dos atendimentos registrados e seus itens."""

    def __init__(self, master: tk.Tk, sistema: SistemaPetShop) -> None:
        super().__init__(master)
        self.title("Atendimentos Registrados")
        self.minsize(720, 460)
        self.atendimentos: List[Atendimento] = sistema.listar_atendimentos()

        frame = ttk.Frame(self, padding=16)
        frame.pack(fill="both", expand=True)

        topo = ttk.Frame(frame)
        topo.pack(fill="x", pady=(0, 8))
        ttk.Label(
            topo,
            text="Histórico de Atendimentos Registrados",
            font=("Segoe UI", 12, "bold"),
        ).pack(side="left")
        ttk.Label(
            topo,
            text=f"Total de registros: {len(self.atendimentos)}",
            foreground="#555555",
        ).pack(side="right")

        frame_lista = ttk.Frame(frame)
        frame_lista.pack(fill="both", expand=True)

        colunas = ("codigo", "entrada", "tutor", "telefone", "animais", "desconto", "total", "retirada")
        self.tree = ttk.Treeview(frame_lista, columns=colunas, show="headings", height=7)
        self.tree.heading("codigo", text="Cód.")
        self.tree.heading("entrada", text="Entrada")
        self.tree.heading("tutor", text="Tutor")
        self.tree.heading("telefone", text="Telefone")
        self.tree.heading("animais", text="Animais")
        self.tree.heading("desconto", text="Desconto")
        self.tree.heading("total", text="Total")
        self.tree.heading("retirada", text="Retirada")

        self.tree.column("codigo", width=55, anchor="center")
        self.tree.column("entrada", width=110, anchor="center")
        self.tree.column("tutor", width=155)
        self.tree.column("telefone", width=110, anchor="center")
        self.tree.column("animais", width=65, anchor="center")
        self.tree.column("desconto", width=100, anchor="e")
        self.tree.column("total", width=90, anchor="e")
        self.tree.column("retirada", width=75, anchor="center")

        scroll = ttk.Scrollbar(frame_lista, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=scroll.set)
        self.tree.pack(side="left", fill="both", expand=True)
        scroll.pack(side="right", fill="y")

        # Painel de detalhes do atendimento selecionado
        frame_detalhes = ttk.LabelFrame(frame, text="Detalhes do Atendimento Selecionado", padding=10)
        frame_detalhes.pack(fill="x", pady=(10, 0))

        self.lbl_meta = ttk.Label(
            frame_detalhes,
            text="Selecione um atendimento acima para ver os animais e serviços registrados.",
            foreground="#555555",
        )
        self.lbl_meta.pack(anchor="w", pady=(0, 6))

        col_itens = ("animal", "porte", "servico", "preco")
        self.tree_itens = ttk.Treeview(frame_detalhes, columns=col_itens, show="headings", height=4)
        self.tree_itens.heading("animal", text="Animal")
        self.tree_itens.heading("porte", text="Porte")
        self.tree_itens.heading("servico", text="Serviço")
        self.tree_itens.heading("preco", text="Preço")

        self.tree_itens.column("animal", width=180)
        self.tree_itens.column("porte", width=120, anchor="center")
        self.tree_itens.column("servico", width=220)
        self.tree_itens.column("preco", width=120, anchor="e")
        self.tree_itens.pack(fill="x")

        self.tree.bind("<<TreeviewSelect>>", self._exibir_detalhes)

        for idx, atend in enumerate(self.atendimentos):
            retirada = atend.calcular_horario_retirada()
            retirada_str = retirada.strftime("%H:%M") if retirada else "-"
            perc = int(atend.calcular_percentual_desconto() * 100)
            self.tree.insert(
                "",
                tk.END,
                iid=str(idx),
                values=(
                    f"#{atend.codigo:03d}",
                    atend.data_hora_entrada.strftime("%d/%m %H:%M"),
                    atend.tutor.nome,
                    atend.tutor.telefone,
                    atend.quantidade_animais_distintos(),
                    f"{perc}% ({formatar_moeda(atend.calcular_desconto())})",
                    formatar_moeda(atend.calcular_total()),
                    retirada_str,
                ),
            )

        if self.atendimentos:
            ultimo = str(len(self.atendimentos) - 1)
            self.tree.selection_set(ultimo)
            self.tree.focus(ultimo)
            self._exibir_detalhes()
        else:
            self.lbl_meta.config(text="Nenhum atendimento registrado até o momento.")

        ttk.Button(frame, text="Fechar", command=self.destroy).pack(anchor="e", pady=(10, 0))
        centralizar_janela(self, 800, 490)

    def _exibir_detalhes(self, _event=None) -> None:
        selecionados = self.tree.selection()
        for item_id in self.tree_itens.get_children():
            self.tree_itens.delete(item_id)

        if not selecionados:
            return

        atend = self.atendimentos[int(selecionados[0])]
        retirada = atend.calcular_horario_retirada()
        retirada_str = retirada.strftime("%d/%m/%Y às %H:%M") if retirada else "-"
        perc = int(atend.calcular_percentual_desconto() * 100)

        self.lbl_meta.config(
            text=(
                f"Atendimento #{atend.codigo:03d}  |  Atendente: {atend.atendente.nome}  |  "
                f"Subtotal: {formatar_moeda(atend.calcular_subtotal())}  |  "
                f"Desconto ({perc}%): {formatar_moeda(atend.calcular_desconto())}  |  "
                f"Retirada: {retirada_str}"
            ),
            foreground="#222222",
        )

        for item in atend.itens:
            self.tree_itens.insert(
                "",
                tk.END,
                values=(
                    item.animal.nome,
                    item.animal.porte.value,
                    item.servico.tipo.value,
                    formatar_moeda(item.preco),
                ),
            )


class JanelaRelatorio(tk.Toplevel):
    """Janela de relatório de faturamento e estatísticas do dia."""

    def __init__(self, master: tk.Tk, sistema: SistemaPetShop) -> None:
        super().__init__(master)
        self.sistema = sistema
        self.title("Relatório de Faturamento e Estatísticas")
        self.minsize(680, 440)

        frame = ttk.Frame(self, padding=16)
        frame.pack(fill="both", expand=True)

        # Cabeçalho + filtro de período
        topo = ttk.Frame(frame)
        topo.pack(fill="x", pady=(0, 12))

        ttk.Label(
            topo,
            text="Relatório de Faturamento e Estatísticas",
            font=("Segoe UI", 12, "bold"),
        ).pack(side="left")

        filtro_box = ttk.Frame(topo)
        filtro_box.pack(side="right")
        ttk.Label(filtro_box, text="Período:").pack(side="left", padx=(0, 6))

        hoje_label = f"Hoje ({date.today().strftime('%d/%m/%Y')})"
        self._opcao_hoje = hoje_label
        self.var_periodo = tk.StringVar(value=hoje_label)
        combo_periodo = ttk.Combobox(
            filtro_box,
            textvariable=self.var_periodo,
            values=[hoje_label, "Todos os registros"],
            state="readonly",
            width=20,
        )
        combo_periodo.pack(side="left")
        combo_periodo.bind("<<ComboboxSelected>>", lambda _e: self._atualizar_dados())

        # Indicadores principais
        frame_resumo = ttk.LabelFrame(frame, text="Resumo Financeiro e Operacional", padding=12)
        frame_resumo.pack(fill="x", pady=(0, 12))
        for col in range(4):
            frame_resumo.columnconfigure(col, weight=1)

        self.lbl_atendimentos = self._criar_indicador(frame_resumo, 0, 0, "Atendimentos")
        self.lbl_animais = self._criar_indicador(frame_resumo, 0, 1, "Animais Atendidos")
        self.lbl_servicos = self._criar_indicador(frame_resumo, 0, 2, "Serviços Realizados")
        self.lbl_top_servico = self._criar_indicador(frame_resumo, 0, 3, "Mais Procurado")

        self.lbl_bruto = self._criar_indicador(frame_resumo, 1, 0, "Faturamento Bruto")
        self.lbl_descontos = self._criar_indicador(frame_resumo, 1, 1, "Descontos Concedidos")
        self.lbl_liquido = self._criar_indicador(
            frame_resumo, 1, 2, "Faturamento Líquido", cor="#1b5e20", negrito=True
        )
        self.lbl_ticket = self._criar_indicador(
            frame_resumo, 1, 3, "Ticket Médio", cor="#1f4e79", negrito=True
        )

        # Tabelas de distribuição (Serviços x Portes)
        corpo = ttk.Frame(frame)
        corpo.pack(fill="both", expand=True)
        corpo.columnconfigure(0, weight=3)
        corpo.columnconfigure(1, weight=2)
        corpo.rowconfigure(0, weight=1)

        frame_serv = ttk.LabelFrame(corpo, text="Por Tipo de Serviço", padding=8)
        frame_serv.grid(row=0, column=0, sticky="nsew", padx=(0, 8))

        self.tree_serv = ttk.Treeview(
            frame_serv, columns=("servico", "qtd", "valor"), show="headings", height=5
        )
        self.tree_serv.heading("servico", text="Serviço")
        self.tree_serv.heading("qtd", text="Qtd.")
        self.tree_serv.heading("valor", text="Valor Bruto")
        self.tree_serv.column("servico", width=150)
        self.tree_serv.column("qtd", width=60, anchor="center")
        self.tree_serv.column("valor", width=110, anchor="e")
        self.tree_serv.pack(fill="both", expand=True)

        frame_porte = ttk.LabelFrame(corpo, text="Por Porte do Animal", padding=8)
        frame_porte.grid(row=0, column=1, sticky="nsew")

        self.tree_porte = ttk.Treeview(
            frame_porte, columns=("porte", "qtd"), show="headings", height=5
        )
        self.tree_porte.heading("porte", text="Porte")
        self.tree_porte.heading("qtd", text="Qtd. Serviços")
        self.tree_porte.column("porte", width=110)
        self.tree_porte.column("qtd", width=100, anchor="center")
        self.tree_porte.pack(fill="both", expand=True)

        ttk.Button(frame, text="Fechar", command=self.destroy).pack(anchor="e", pady=(10, 0))

        self._atualizar_dados()
        centralizar_janela(self, 720, 465)

    def _criar_indicador(
        self,
        parent: ttk.Frame,
        linha: int,
        coluna: int,
        titulo: str,
        cor: str = "#1a1a1a",
        negrito: bool = False,
    ) -> ttk.Label:
        bloco = ttk.Frame(parent, padding=(4, 4))
        bloco.grid(row=linha, column=coluna, sticky="w", padx=(0, 10), pady=2)
        ttk.Label(bloco, text=titulo, font=("Segoe UI", 8), foreground="#555555").pack(anchor="w")
        fonte = ("Segoe UI", 11, "bold") if negrito else ("Segoe UI", 10, "bold")
        lbl_valor = ttk.Label(bloco, text="-", font=fonte, foreground=cor)
        lbl_valor.pack(anchor="w")
        return lbl_valor

    def _atualizar_dados(self) -> None:
        apenas_hoje = self.var_periodo.get() == self._opcao_hoje
        rel = self.sistema.gerar_relatorio_diario(apenas_data=apenas_hoje)

        self.lbl_atendimentos.config(text=str(rel["total_atendimentos"]))
        self.lbl_animais.config(text=str(rel["total_animais"]))
        self.lbl_servicos.config(text=str(rel["total_servicos"]))
        self.lbl_top_servico.config(text=rel["servico_mais_procurado"])
        self.lbl_bruto.config(text=formatar_moeda(rel["faturamento_bruto"]))
        self.lbl_descontos.config(text=formatar_moeda(rel["total_descontos"]))
        self.lbl_liquido.config(text=formatar_moeda(rel["faturamento_liquido"]))
        self.lbl_ticket.config(text=formatar_moeda(rel["ticket_medio"]))

        for item_id in self.tree_serv.get_children():
            self.tree_serv.delete(item_id)
        for nome_servico, qtd in rel["contagem_servicos"].items():
            valor = rel["faturamento_servicos"][nome_servico]
            self.tree_serv.insert("", tk.END, values=(nome_servico, qtd, formatar_moeda(valor)))

        for item_id in self.tree_porte.get_children():
            self.tree_porte.delete(item_id)
        for nome_porte, qtd in rel["contagem_portes"].items():
            self.tree_porte.insert("", tk.END, values=(nome_porte, qtd))


class AplicacaoPetShop(tk.Tk):
    """Janela principal do sistema de controle de banho e tosa."""

    def __init__(self, sistema: Optional[SistemaPetShop] = None) -> None:
        super().__init__()
        self.sistema = sistema or SistemaPetShop()
        self.itens_rascunho: List[Tuple[Animal, Servico]] = []

        self.title("Pet Shop - Banho e Tosa")
        self.minsize(650, 560)

        style = ttk.Style(self)
        if "vista" in style.theme_names():
            style.theme_use("vista")
        elif "clam" in style.theme_names():
            style.theme_use("clam")

        self._construir_interface()
        centralizar_janela(self, 700, 595)
        self.withdraw()
        self.after(50, self._abrir_login)

    def _abrir_login(self) -> None:
        TelaLogin(self, self.sistema, on_sucesso=self._exibir_principal)

    def _exibir_principal(self) -> None:
        if self.sistema.atendente_logado:
            self.lbl_atendente.config(text=f"Atendente: {self.sistema.atendente_logado.nome}")
        self.deiconify()
        self.entry_tutor.focus_set()

    def _construir_interface(self) -> None:
        main = ttk.Frame(self, padding=18)
        main.pack(fill="both", expand=True)

        # Cabeçalho
        topo = ttk.Frame(main)
        topo.pack(fill="x", pady=(0, 12))

        ttk.Label(
            topo,
            text="Pet Shop - Banho e Tosa",
            font=("Segoe UI", 15, "bold"),
        ).pack(side="left")

        acoes_topo = ttk.Frame(topo)
        acoes_topo.pack(side="right")

        self.lbl_atendente = ttk.Label(acoes_topo, text="Atendente: -", foreground="#555555")
        self.lbl_atendente.pack(side="left", padx=(0, 10))
        ttk.Button(acoes_topo, text="Relatório", command=self._abrir_relatorio).pack(side="left", padx=(0, 6))
        ttk.Button(acoes_topo, text="Histórico", command=self._abrir_historico).pack(side="left", padx=(0, 6))
        ttk.Button(acoes_topo, text="Sair", command=self._sair).pack(side="left")

        # Dados do Tutor
        frame_tutor = ttk.LabelFrame(main, text="Dados do Tutor", padding=10)
        frame_tutor.pack(fill="x", pady=(0, 10))
        frame_tutor.columnconfigure(1, weight=1)

        ttk.Label(frame_tutor, text="Tutor:").grid(row=0, column=0, sticky="w", pady=4, padx=(0, 8))
        self.entry_tutor = ttk.Entry(frame_tutor)
        self.entry_tutor.grid(row=0, column=1, sticky="ew", pady=4)

        ttk.Label(frame_tutor, text="Telefone:").grid(row=1, column=0, sticky="w", pady=4, padx=(0, 8))
        self.entry_telefone = ttk.Entry(frame_tutor)
        self.entry_telefone.grid(row=1, column=1, sticky="ew", pady=4)

        # Formulário de inclusão de animal e serviço
        frame_add = ttk.LabelFrame(main, text="Incluir Animal e Serviço", padding=10)
        frame_add.pack(fill="x", pady=(0, 10))
        frame_add.columnconfigure(0, weight=2)
        frame_add.columnconfigure(1, weight=1)
        frame_add.columnconfigure(2, weight=2)
        frame_add.columnconfigure(3, weight=1)

        ttk.Label(frame_add, text="Nome do Animal:").grid(row=0, column=0, sticky="w")
        ttk.Label(frame_add, text="Porte:").grid(row=0, column=1, sticky="w", padx=(8, 0))
        ttk.Label(frame_add, text="Serviço:").grid(row=0, column=2, sticky="w", padx=(8, 0))
        ttk.Label(frame_add, text="Preço:").grid(row=0, column=3, sticky="w", padx=(8, 0))

        self.entry_animal = ttk.Entry(frame_add)
        self.entry_animal.grid(row=1, column=0, sticky="ew", pady=(3, 0))
        self.entry_animal.bind("<Return>", lambda _e: self._adicionar_item())

        self.var_porte = tk.StringVar(value=Porte.PEQUENO.value)
        self.combo_porte = ttk.Combobox(
            frame_add,
            textvariable=self.var_porte,
            values=[p.value for p in Porte],
            state="readonly",
            width=12,
        )
        self.combo_porte.grid(row=1, column=1, sticky="ew", padx=(8, 0), pady=(3, 0))
        self.combo_porte.bind("<<ComboboxSelected>>", lambda _e: self._atualizar_preco_preview())

        self.var_servico = tk.StringVar(value=TipoServico.BANHO.value)
        self.combo_servico = ttk.Combobox(
            frame_add,
            textvariable=self.var_servico,
            values=[s.value for s in TipoServico],
            state="readonly",
            width=18,
        )
        self.combo_servico.grid(row=1, column=2, sticky="ew", padx=(8, 0), pady=(3, 0))
        self.combo_servico.bind("<<ComboboxSelected>>", lambda _e: self._atualizar_preco_preview())

        self.lbl_preco_preview = ttk.Label(frame_add, text="R$ 45,00", font=("Segoe UI", 9, "bold"))
        self.lbl_preco_preview.grid(row=1, column=3, sticky="w", padx=(10, 0), pady=(3, 0))

        botoes_item = ttk.Frame(frame_add)
        botoes_item.grid(row=2, column=0, columnspan=4, sticky="ew", pady=(8, 0))
        ttk.Label(
            botoes_item,
            text="Desconto progressivo: 2 animais (5%), 3 animais (10%), 4+ animais (15%)",
            font=("Segoe UI", 8),
            foreground="#666666",
        ).pack(side="left")
        ttk.Button(botoes_item, text="Adicionar Animal", command=self._adicionar_item).pack(side="right")
        ttk.Button(botoes_item, text="Remover Selecionado", command=self._remover_item).pack(
            side="right", padx=(0, 6)
        )

        # Tabela Animais (conforme wireframe)
        ttk.Label(main, text="Animais:", font=("Segoe UI", 9, "bold")).pack(anchor="w")

        frame_tabela = ttk.Frame(main)
        frame_tabela.pack(fill="both", expand=True, pady=(4, 10))

        colunas = ("nome", "porte", "servico", "preco")
        self.tree = ttk.Treeview(frame_tabela, columns=colunas, show="headings", height=7)
        self.tree.heading("nome", text="Nome")
        self.tree.heading("porte", text="Porte")
        self.tree.heading("servico", text="Serviço")
        self.tree.heading("preco", text="Preço")

        self.tree.column("nome", width=185)
        self.tree.column("porte", width=110, anchor="center")
        self.tree.column("servico", width=195)
        self.tree.column("preco", width=115, anchor="e")

        scroll = ttk.Scrollbar(frame_tabela, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=scroll.set)

        self.tree.pack(side="left", fill="both", expand=True)
        scroll.pack(side="right", fill="y")

        # Resumo e botão Registrar
        rodape = ttk.Frame(main)
        rodape.pack(fill="x", pady=(4, 0))

        resumo = ttk.Frame(rodape)
        resumo.pack(side="left", fill="x", expand=True)

        self.lbl_subtotal = ttk.Label(resumo, text="Subtotal: R$ 0,00")
        self.lbl_subtotal.grid(row=0, column=0, sticky="w", padx=(0, 22))

        self.lbl_desconto = ttk.Label(resumo, text="Desconto (0%): R$ 0,00", foreground="#2e7d32")
        self.lbl_desconto.grid(row=0, column=1, sticky="w")

        self.lbl_total = ttk.Label(resumo, text="Total: R$ 0,00", font=("Segoe UI", 12, "bold"))
        self.lbl_total.grid(row=1, column=0, sticky="w", padx=(0, 22), pady=(4, 0))

        self.lbl_retirada = ttk.Label(
            resumo,
            text="Previsão de retirada: --:--",
            font=("Segoe UI", 9, "bold"),
            foreground="#1f4e79",
        )
        self.lbl_retirada.grid(row=1, column=1, sticky="w", pady=(4, 0))

        botoes_acao = ttk.Frame(rodape)
        botoes_acao.pack(side="right", anchor="s")

        ttk.Button(botoes_acao, text="Limpar", command=self._limpar_formulario).pack(side="left", padx=(0, 8))
        ttk.Button(botoes_acao, text="Registrar", command=self._registrar_atendimento).pack(side="left")

        self._atualizar_preco_preview()

    def _porte_selecionado(self) -> Porte:
        return Porte.from_value(self.var_porte.get())

    def _servico_selecionado(self) -> TipoServico:
        return TipoServico.from_value(self.var_servico.get())

    def _atualizar_preco_preview(self) -> None:
        preco = self.sistema.consultar_preco(self._servico_selecionado(), self._porte_selecionado())
        self.lbl_preco_preview.config(text=formatar_moeda(preco))

    def _adicionar_item(self) -> None:
        nome_animal = self.entry_animal.get().strip()
        porte = self._porte_selecionado()
        tipo_servico = self._servico_selecionado()

        try:
            animal = Animal(nome_animal, porte)
        except ValueError as erro:
            messagebox.showwarning("Atenção", str(erro), parent=self)
            self.entry_animal.focus_set()
            return

        for animal_ex, servico_ex in self.itens_rascunho:
            if animal_ex == animal and servico_ex.tipo == tipo_servico:
                messagebox.showwarning(
                    "Serviço duplicado",
                    f"O animal '{animal.nome}' já possui o serviço '{tipo_servico.value}' adicionado.",
                    parent=self,
                )
                return

        servico = Servico(tipo_servico)
        self.itens_rascunho.append((animal, servico))

        preco = servico.calcular_preco(porte)
        self.tree.insert("", tk.END, values=(animal.nome, porte.value, servico.tipo.value, formatar_moeda(preco)))

        self.entry_animal.delete(0, tk.END)
        self.entry_animal.focus_set()
        self._atualizar_resumo()

    def _remover_item(self) -> None:
        selecionados = self.tree.selection()
        if not selecionados:
            messagebox.showinfo("Aviso", "Selecione um item na tabela para remover.", parent=self)
            return

        for item_id in reversed(selecionados):
            indice = self.tree.index(item_id)
            self.tree.delete(item_id)
            if 0 <= indice < len(self.itens_rascunho):
                self.itens_rascunho.pop(indice)

        self._atualizar_resumo()

    def _atualizar_resumo(self) -> None:
        atend = self.sistema.simular_resumo(self.itens_rascunho)
        if not atend:
            self.lbl_subtotal.config(text="Subtotal: R$ 0,00")
            self.lbl_desconto.config(text="Desconto (0%): R$ 0,00")
            self.lbl_total.config(text="Total: R$ 0,00")
            self.lbl_retirada.config(text="Previsão de retirada: --:--")
            return

        perc = int(atend.calcular_percentual_desconto() * 100)
        retirada = atend.calcular_horario_retirada()
        retirada_str = retirada.strftime("%H:%M") if retirada else "--:--"

        self.lbl_subtotal.config(text=f"Subtotal: {formatar_moeda(atend.calcular_subtotal())}")
        self.lbl_desconto.config(text=f"Desconto ({perc}%): - {formatar_moeda(atend.calcular_desconto())}")
        self.lbl_total.config(text=f"Total: {formatar_moeda(atend.calcular_total())}")
        self.lbl_retirada.config(text=f"Previsão de retirada: {retirada_str}")

    def _registrar_atendimento(self) -> None:
        nome_tutor = self.entry_tutor.get().strip()
        telefone = self.entry_telefone.get().strip()

        try:
            atendimento = self.sistema.criar_atendimento(nome_tutor, telefone)
            for animal, servico in self.itens_rascunho:
                atendimento.adicionar_item(animal, servico)
            registrado = self.sistema.registrar_atendimento(atendimento)
        except (ValueError, PermissionError) as erro:
            messagebox.showwarning("Dados inválidos", str(erro), parent=self)
            return

        retirada = registrado.calcular_horario_retirada()
        retirada_str = retirada.strftime("%d/%m/%Y às %H:%M") if retirada else "-"
        perc = int(registrado.calcular_percentual_desconto() * 100)

        resumo_texto = (
            f"Atendimento #{registrado.codigo:03d} registrado com sucesso!\n\n"
            f"Tutor: {registrado.tutor.nome} ({registrado.tutor.telefone})\n"
            f"Animais atendidos: {registrado.quantidade_animais_distintos()} "
            f"({len(registrado.itens)} serviço(s))\n"
            f"Subtotal: {formatar_moeda(registrado.calcular_subtotal())}\n"
            f"Desconto ({perc}%): {formatar_moeda(registrado.calcular_desconto())}\n"
            f"Total a pagar: {formatar_moeda(registrado.calcular_total())}\n"
            f"Horário previsto de retirada: {retirada_str}"
        )
        messagebox.showinfo("Atendimento Registrado", resumo_texto, parent=self)
        self._limpar_formulario()

    def _limpar_formulario(self) -> None:
        self.entry_tutor.delete(0, tk.END)
        self.entry_telefone.delete(0, tk.END)
        self.entry_animal.delete(0, tk.END)
        self.itens_rascunho.clear()
        for item_id in self.tree.get_children():
            self.tree.delete(item_id)
        self._atualizar_resumo()
        self.entry_tutor.focus_set()

    def _abrir_relatorio(self) -> None:
        JanelaRelatorio(self, self.sistema)

    def _abrir_historico(self) -> None:
        JanelaHistorico(self, self.sistema)

    def _sair(self) -> None:
        self.sistema.encerrar_sessao()
        self._limpar_formulario()
        self.withdraw()
        self._abrir_login()
