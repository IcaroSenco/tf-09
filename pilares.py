# Os pilares na árvore de arquivos: herança, polimorfismo, abstração e interface.
# Rodar no terminal: python3 pilares.py
#
# O Item da Aula 08 tinha um booleano (eh_pasta) e vários "if eh_pasta".
# Aqui ele vira três classes: Item (o geral), Pasta e Arquivo (os específicos),
# e quem usa a árvore deixa de perguntar "você é pasta?".
from abc import ABC, abstractmethod


# INTERFACE: contrato puro, sem estado e sem implementação.
# Quem assina promete saber dizer o próprio tamanho em bytes.
class Medivel(ABC):
    __slots__ = ()

    @abstractmethod
    def tamanho(self):
        pass


# ABSTRAÇÃO + HERANÇA: o que toda pasta e todo arquivo têm em comum.
# Não dá para criar um Item "solto": ele é só o recorte do essencial.
class Item(Medivel):
    __slots__ = ("__nome", "__pai")

    def __init__(self, nome, pai=None):
        self.__validar_nome(nome)
        self.__nome = nome
        self.__pai = None

        if pai is not None:
            self.mover_para(pai)

    def __validar_nome(self, nome):
        if nome == "" or "/" in nome:
            raise ValueError("nome inválido: " + repr(nome))

    @property
    def nome(self):
        return self.__nome

    @nome.setter
    def nome(self, novo_nome):
        self.__validar_nome(novo_nome)
        self.__nome = novo_nome

    @property
    def pai(self):
        return self.__pai

    def mover_para(self, destino):
        if destino is self.__pai:
            return

        destino._receber(self)          # cada tipo decide se aceita
        if self.__pai is not None:
            self.__pai._soltar(self)
        self.__pai = destino

    # PROTEGIDO: o gancho que as filhas sobrescrevem. Por padrão, recusa.
    def _receber(self, item):
        raise ValueError(self.__nome + " é um arquivo, não pode conter itens")

    def caminho(self):
        if self.__pai is None:
            return self.__nome
        return self.__pai.caminho() + "/" + self.__nome

    def profundidade(self):
        if self.__pai is None:
            return 0
        return self.__pai.profundidade() + 1

    @abstractmethod
    def mostrar(self):
        pass


class Arquivo(Item):
    __slots__ = ("__bytes",)

    def __init__(self, nome, tamanho_bytes, pai=None):
        if tamanho_bytes < 0:
            raise ValueError("tamanho não pode ser negativo")
        self.__bytes = tamanho_bytes
        super().__init__(nome, pai)

    def tamanho(self):
        return self.__bytes

    def mostrar(self):
        recuo = "    " * self.profundidade()
        print(recuo + self.nome + " (" + str(self.tamanho()) + " B)")


class Pasta(Item):
    __slots__ = ("__filhos",)

    def __init__(self, nome, pai=None):
        self.__filhos = []
        super().__init__(nome, pai)

    @property
    def filhos(self):
        return tuple(self.__filhos)

    # OVERRIDE do gancho protegido: a pasta aceita, desde que não crie um ciclo.
    def _receber(self, item):
        ancestral = self
        while ancestral is not None:
            if ancestral is item:
                raise ValueError("não dá para mover " + item.nome + " para dentro dela mesma")
            ancestral = ancestral.pai
        self.__filhos.append(item)

    def _soltar(self, item):
        self.__filhos.remove(item)

    # POLIMORFISMO: a pasta soma o que tem dentro; nenhum filho é perguntado
    # se é pasta ou arquivo, cada um responde do seu jeito.
    def tamanho(self):
        total = 0
        for filho in self.__filhos:
            total = total + filho.tamanho()
        return total

    def mostrar(self):
        recuo = "    " * self.profundidade()
        print(recuo + self.nome + "/ (" + str(self.tamanho()) + " B)")
        for filho in self.__filhos:
            filho.mostrar()


# Outra classe que assina o contrato SEM ser da árvore: a Lixeira.
class Lixeira(Medivel):
    __slots__ = ("__descartados",)

    def __init__(self):
        self.__descartados = []

    def descartar(self, arquivo):
        self.__descartados.append(arquivo)

    def tamanho(self):
        total = 0
        for arquivo in self.__descartados:
            total = total + arquivo.tamanho()
        return total


# Quem usa o contrato não sabe (nem quer saber) quem está do outro lado.
def espaco_total(coisas):
    total = 0
    for coisa in coisas:
        total = total + coisa.tamanho()
    return total


def tentar(rotulo, acao):
    try:
        acao()
        print(rotulo, "-> passou (!)")
    except Exception as erro:
        print(rotulo, "->", type(erro).__name__ + ":", erro)


# HERANÇA: o Atalho é um Item, como o atalho do Windows ou o link simbólico
# do Linux. Nome, pai, mover_para e caminho vêm prontos de Item; aqui fica
# só o que é próprio dele: o destino para onde ele aponta.
class Atalho(Item):
    # ENCAPSULAMENTO: o destino é privado e declarado em __slots__.
    __slots__ = ("__destino",)

    def __init__(self, nome, destino, pai=None):
        # Valida antes de entrar na árvore, com a MESMA regra do
        # redirecionar: assim um atalho inválido nem chega a ser pendurado.
        self.__validar_destino(destino, pai)
        self.__destino = destino
        super().__init__(nome, pai)

    # Só leitura: não existe setter, então atalho.destino = x dá erro.
    @property
    def destino(self):
        return self.__destino

    # Única porta para trocar o destino, sempre passando pela validação.
    def redirecionar(self, novo_destino):
        self.__validar_destino(novo_destino, self.pai)
        self.__destino = novo_destino

    # Regra do destino: não pode ser o próprio atalho nem nenhuma pasta
    # acima dele (seguir o atalho levaria de volta para onde ele está).
    # O pai é recebido como parâmetro porque, no construtor, o atalho
    # ainda não foi pendurado na árvore.
    def __validar_destino(self, novo_destino, pai):
        if novo_destino is self:
            raise ValueError("o atalho " + self.nome + " não pode apontar para si mesmo")
        ancestral = pai
        while ancestral is not None:
            if ancestral is novo_destino:
                raise ValueError("o atalho não pode apontar para " + novo_destino.nome + ", que o contém")
            ancestral = ancestral.pai

    # POLIMORFISMO: o atalho ocupa 1 byte, não importa o tamanho do destino.
    def tamanho(self):
        return 1

    # POLIMORFISMO: mostra para onde aponta, com o mesmo recuo dos outros.
    def mostrar(self):
        recuo = "    " * self.profundidade()
        print(recuo + self.nome + " -> " + self.__destino.caminho())


# --- Testando o Atalho -------------------------------------------------------
disco = Pasta("C:")
usuarios = Pasta("Users", disco)
icaro = Pasta("icaro", usuarios)
desktop = Pasta("Desktop", icaro)
documentos = Pasta("Documentos", icaro)
laudos = Pasta("Laudos", documentos)
laudo_talude = Arquivo("laudo-talude.pdf", 4200, laudos)
orcamento = Arquivo("orcamento-muro.xlsx", 900, documentos)

# Um atalho para um arquivo e outro para uma pasta, os dois no Desktop.
atalho_laudo = Atalho("laudo-talude.lnk", laudo_talude, desktop)
atalho_laudos = Atalho("Laudos.lnk", laudos, desktop)

disco.mostrar()

# INTERFACE: o atalho entra no espaco_total sem mudar nada na função.
lixeira = Lixeira()
lixeira.descartar(Arquivo("rascunho.txt", 40))
print(espaco_total([orcamento, desktop, lixeira]))   # 900 + (1 + 1) + 40 = 942

# Trocar o destino pelo caminho certo funciona.
atalho_laudo.redirecionar(orcamento)
atalho_laudo.mostrar()

# As três tentativas que precisam falhar.
tentar("atalho_laudo.destino = laudos", lambda: setattr(atalho_laudo, "destino", laudos))
tentar("atalho apontando para si mesmo", lambda: atalho_laudo.redirecionar(atalho_laudo))
tentar("atalho apontando para a própria pasta", lambda: Atalho("loop.lnk", desktop, desktop))
