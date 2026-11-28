# Calibração de sensores de baixo custo para medição de tensão em redes de distribuição

Testamos 24 unidades do modelo ZMPT101B em uma bancada com fonte programável, entre março e junho de 2025. A tensão de referência foi aplicada em degraus de 5 V, de 100 V a 240 V, com 40 repetições por degrau e intervalo de 90 s. O desvio máximo observado ficou em 0,8 % da leitura para tensões acima de 180 V, mas chegou a 3,4 % abaixo de 120 V (\cite[p.~221]{silva2024sensores}).

A deriva térmica explica a maior parte desse erro. Entre 18 °C e 42 °C, o coeficiente de temperatura medido foi de -0,031 %/°C (IC 95 %: -0,041 a -0,021), obtido por regressão linear sobre 920 observações pareadas. A correção proposta nesse modelo reduz o erro de 3,4 % para 1,1 % no mesmo intervalo, com custo adicional de R$ 4,20 por unidade.

Duas limitações restringem a extrapolação. Primeiro, a bancada não reproduziu distorção harmônica acima de 5 % de THD; em campo, inversores fotovoltaicos podem elevar o THD a 12 %. Segundo, os ensaios cobriram apenas regime permanente, de modo que a resposta a transitórios de chaveamento permanece uma hipótese, não um resultado. Para o caso de uso avaliado, isto é, medição de tensão RMS em intervalos de 15 min, o erro corrigido permanece dentro da tolerância de 1,5 % exigida pelo \cite{aneel2023modulo}.
