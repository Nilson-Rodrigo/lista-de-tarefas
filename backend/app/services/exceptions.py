"""Erros de negócio independentes do protocolo HTTP."""


class TarefaNaoEncontrada(Exception):
    pass


class EmailEmUso(Exception):
    pass


class CredenciaisInvalidas(Exception):
    pass
