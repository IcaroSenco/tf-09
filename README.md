# TF 09 · Os 3 pilares com o Atalho

- **Encapsulamento:** quem usa o atalho só precisa saber que ele tem um `destino` para ler e um `redirecionar()` para trocar; o atributo privado `__destino` e a validação que impede apontar para si mesmo ou para a pasta onde ele está ficam escondidos.
- **Herança:** quem usa sabe que o Atalho é um Item, então ele tem nome, pai, `mover_para()` e `caminho()`; como isso é feito fica no Item, e o Atalho não repete nenhuma linha.
- **Polimorfismo:** quem chama `tamanho()` ou `mostrar()` não pergunta se é pasta, arquivo ou atalho; a implementação é que muda: o atalho responde 1 byte e mostra `nome -> caminho do destino`.
- **Interface:** como o Atalho herda o contrato `Medivel`, ele entra no `espaco_total()` sem nenhuma mudança na função.
