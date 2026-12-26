import os
import queue
import threading

import customtkinter as ctk

import core


class App(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("APEX PC Optimizer")
        self.geometry("760x560")
        self.fila = queue.Queue()
        self.planos = {}

        ctk.CTkLabel(self, text="APEX PC Optimizer", font=("Segoe UI", 24, "bold")).pack(pady=(16, 8))
        linha = ctk.CTkFrame(self, fg_color="transparent")
        linha.pack()
        for nome in core.DIAGNOSTICOS:
            ctk.CTkButton(linha, text=nome, width=130,
                          command=lambda n=nome: self.diagnosticar(n)).pack(side="left", padx=4)

        config = ctk.CTkFrame(self, fg_color="transparent")
        config.pack(pady=10)
        ctk.CTkLabel(config, text="Plano de energia:").pack(side="left", padx=6)
        self.menu = ctk.CTkOptionMenu(config, values=["Carregando..."], command=self.trocar_plano)
        self.menu.pack(side="left", padx=6)
        for texto, uri in (("Apps de inicialização", "ms-settings:startupapps"),
                           ("Armazenamento", "ms-settings:storagesense")):
            ctk.CTkButton(config, text=texto, command=lambda u=uri: os.startfile(u)).pack(side="left", padx=4)

        self.saida = ctk.CTkTextbox(self, font=("Consolas", 12), wrap="none")
        self.saida.pack(fill="both", expand=True, padx=24, pady=(4, 20))

        self.executar(core.planos, self.mostrar_planos)
        self.after(100, self.verificar_fila)

    def escrever(self, texto):
        self.saida.delete("1.0", "end")
        self.saida.insert("end", texto)

    def executar(self, tarefa, ao_terminar):
        def trabalho():
            try:
                self.fila.put((ao_terminar, tarefa()))
            except Exception as erro:
                self.fila.put((self.escrever, f"Erro: {erro}"))

        threading.Thread(target=trabalho, daemon=True).start()

    def verificar_fila(self):
        while not self.fila.empty():
            funcao, resultado = self.fila.get()
            funcao(resultado)
        self.after(100, self.verificar_fila)

    def diagnosticar(self, nome):
        self.escrever("Consultando...")
        self.executar(lambda: core.diagnostico(nome), self.escrever)

    def mostrar_planos(self, planos):
        self.planos = planos
        if planos:
            self.menu.configure(values=list(planos))
            self.menu.set(next((n for n, (_, ativo) in planos.items() if ativo), next(iter(planos))))

    def trocar_plano(self, nome):
        if nome in self.planos:
            guid = self.planos[nome][0]
            self.executar(lambda: core.ativar_plano(guid),
                          lambda _: self.escrever(f"Plano ativo: {nome}"))


if __name__ == "__main__":
    ctk.set_appearance_mode("dark")
    App().mainloop()
