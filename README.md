
## Analiza complexitatii

Algoritmul NSGA-II are urmatoarele complexitati:

- Generarea populatiei: O(N)
- Sortarea nedominata: O(M * N^2)
- Calcularea crowding distance: O(M * N log N)
- Selectia, crossover-ul si mutatia: O(N)

Complexitatea temporala totala pentru G generatii este O(G * M * N^2).

Deoarece proiectul foloseste doua obiective, complexitatea se poate exprima ca O(G * N^2).

Complexitatea spatiala este O(N^2), datorita memorarii relatiilor de dominanta dintre indivizi.


## Modelul matematic

Problema urmareste optimizarea simultana a doua obiective:

1. Minimizarea costului total al vacantei.
2. Maximizarea satisfactiei turistice.

### Calculul costului

Costul total este calculat astfel:

C(d) = T + d * (A + V)

Unde:
- T = costul transportului;
- A = costul cazarii pe noapte;
- V = costul activitatilor pe zi;
- d = numarul de zile.

### Calculul satisfactiei

Satisfactia este calculata folosind formula:

S(d) = r * d - 0.2 * (d - 1)^2

Unde:
- r = ratingul destinatiei;
- d = numarul de zile.

Penalizarea introduce randamente descrescatoare pentru zilele suplimentare.

### Restrictii

- Durata vacantei este intre 3 si 14 zile.
- Destinatia trebuie sa existe in lista disponibila.
- Costul trebuie sa se incadreze in bugetul utilizatorului, atunci cand acesta aplica filtrul de buget.

### Optimizarea Pareto

NSGA-II minimizeaza urmatoarele doua valori:

f1 = C(d)

f2 = -S(d)

Satisfactia este negata pentru ca algoritmul nostru minimizeaza ambele obiective.

