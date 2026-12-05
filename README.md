# Lâmina

Site (PWA) de testes de Biologia para estudar para as provas finais. Cada teste tem 15 questões de múltipla escolha. As questões erradas, chutadas ou respondidas na dúvida voltam nos testes seguintes até serem dominadas.

- **Endereço:** https://osmar-junior.github.io/quiz-estudos/
- **Login:** conta Google (Firebase Authentication). Só as contas listadas nas regras do Firestore conseguem ler e gravar progresso.
- **Dados:** as questões ficam em `data/banco.json`; o progresso de cada usuário fica no Firestore, em `usuarios/{uid}`.
- **Modo de teste sem login:** abra o endereço com `?local=1` (o progresso fica só no navegador).

## Como funciona a revisão

Depois de marcar a alternativa, o aluno informa a segurança (Certeza, Acho que sim, Na dúvida, Chutei), e isso confirma a resposta.

| Situação | Efeito |
|---|---|
| Errou, ou acertou no chute | Volta ao estágio 0 e reaparece no próximo teste |
| Acertou na dúvida | Fica no estágio em que está |
| Acertou com segurança | Avança um estágio; questão nova acertada com segurança vai direto ao estágio 2 |
| Avançada no estágio 2 | Precisa de dois acertos seguros para ficar dominada |

Intervalos por estágio, em número de testes: 1, 2, 4 e 8. Cada teste reúne até 9 questões de revisão e completa com questões novas, das básicas para as avançadas.

## Como atualizar as questões

1. Edite os arquivos em `data/fontes/` (formato descrito em `tools/montar_banco.py`).
2. Rode `python3 tools/montar_banco.py`. O script valida o banco e gera `data/banco.json`.
3. Publique o commit. O GitHub Pages atualiza o site em cerca de um minuto.

Os IDs das questões não devem mudar, pois o progresso do aluno é guardado por ID.
