# Akermanova redukcija na SAT — modularna verzija

**Prvo otvori [prati_primer.py](prati_primer.py).** U njemu je jedan zadovoljiv primer i pet poziva redom: parsiraj, ukloni funkcije, napravi KNF, pokreni SAT rešavač, rekonstruiši model. Za svaki poziv možeš da otvoriš definiciju i posle se vratiš na sledeću liniju primera.

Posle raspakivanja, otvori terminal u direktorijumu u kojem vidiš `ackermann_sat.py` i pokreni primer:

```sh
python -m pip install -r requirements.txt
python prati_primer.py
```

Za praćenje same redukcije dovoljan je Python 3.10 ili noviji:

```sh
python ackermann_sat.py "a=b & f(a)!=f(b)" --show-steps --cnf-only
```

## Kojim redom čitati kod

| Korak | Otvori | Šta pratiš |
| --- | --- | --- |
| 1. Sintaksa | [termi.py](akerman/jezik/termi.py), [formule.py](akerman/jezik/formule.py) | Šta u stablu predstavljaju `Term`, `Equal`, `Binary` i ostali čvorovi. |

| 2. Parsiranje | [lekser.py](akerman/jezik/lekser.py) → [parser.py](akerman/jezik/parser.py) | Tekst prelazi u tokene, a tokeni u `Formula`. Metode za prioritete veznika i parsiranje terma. |

| 3. Akerman | [podtermi.py](akerman/redukcija/podtermi.py) → [akerman.py](akerman/redukcija/akerman.py) i [konzistentnost.py](akerman/redukcija/konzistentnost.py) | Za `f(a)` i `f(b)` nastaju sveže konstante i implikacija koja povezuje njihove vrednosti. [obilazak.py](akerman/jezik/obilazak.py) sadrži poznatu funkciju `transform_atoms`. |

| 4. Jednakosti i KNF | [kodiranje.py](akerman/iskazna/kodiranje.py), zatim [knf.py](akerman/iskazna/knf.py), [cajtin.py](akerman/iskazna/cajtin.py) i [tranzitivnost.py](akerman/iskazna/tranzitivnost.py) | U `encode_to_cnf` vidi se gde nastaju iskazna slova, gde se kodira koren i gde se u istu KNF dodaju druge dve grupe klauza. |

| 5. MiniSat | [pysat_backend.py](akerman/resavaci/pysat_backend.py) i [rezultat.py](akerman/resavaci/rezultat.py) | Kako se `cnf.clauses` predaju rešavaču i kako izgleda vraćeni `SolverResult`. |

| 6. Model | [rekonstrukcija.py](akerman/model/rekonstrukcija.py), [klase.py](akerman/model/klase.py), [interpretacija.py](akerman/model/interpretacija.py) | SAT dodela → klase → domen i funkcijske tabele → provera originalne formule. |

| 7. Komandna linija i ispis | [cli.py](akerman/cli.py), [koraci.py](akerman/izlaz/koraci.py), [model.py](akerman/izlaz/model.py), [izvoz.py](akerman/izlaz/izvoz.py) | Učitavanje argumenata, `--show-steps`, `--model`, DIMACS i JSON. |

**Za drugi prolaz.** [tok.py](akerman/tok.py) povezuje dve matematičke redukcije u `reduce_formula`. [literali.py](akerman/iskazna/literali.py) sadrži negaciju i zapis literala; [formatiranje.py](akerman/jezik/formatiranje.py) i [greske.py](akerman/jezik/greske.py) ispis formule i sintaksne greške. Za zaseban MiniSat otvori [spoljni_minisat.py](akerman/resavaci/spoljni_minisat.py) i [minisat_izlaz.py](akerman/resavaci/minisat_izlaz.py).

[ackermann_sat.py](ackermann_sat.py) je i dalje ulazna skripta. [api.py](akerman/api.py) okuplja postojeća javna imena, pa prethodni primeri i testovi i dalje mogu da koriste `from ackermann_sat import parse_formula, reduce_formula`. Module u paketu `akerman/` uvoziš iz drugih modula; ceo program pokrećeš iz korena projekta.

## Instalacija

Potreban je Python 3.10 ili noviji. Iz raspakovanog direktorijuma projekta pokreni:

```sh
python -m pip install -r requirements.txt
```

Na sistemima gde se Python 3 pokreće komandom `python3`, zameni `python` sa `python3` u svim komandama. Preporučena je instalacija u zasebnom virtuelnom okruženju. Paket se instalira pod imenom `python-sat`, a uvozi kao `pysat`.

Podrazumevani režim koristi MiniSat 2.2 kroz PySAT (`Minisat22`); zaseban izvršni fajl `minisat` nije potreban. Verzije zavisnosti iste su kao u prvobitnom projektu.

## Brzo pokretanje

```sh
python ackermann_sat.py "a = b & f(a) != f(b)"
```

Očekivan rezultat: `REZULTAT: UNSAT`.

```sh
python ackermann_sat.py "a != b & f(a) = f(b)" --model
```

Očekivan rezultat: `REZULTAT: SAT`, uz prikaz domena i interpretacija konstanti i funkcije. Konkretni brojevi elemenata modela mogu se razlikovati; važna su svojstva jednakosti i vrednost polazne formule.

Ulaz iz UTF-8 fajla:

```sh
python ackermann_sat.py --file examples/03_ugnjezdene_funkcije.txt
```

Svi koraci redukcije i izvoz rezultata:

```sh
python ackermann_sat.py --file examples/02_zadovoljiva.txt --show-steps --model --dimacs formula.cnf --json rezultat.json
```

Opcija `--show-steps` prikazuje oznake podterama, `PHI_FLAT`, uslove `C`, njihovo iskazno kodiranje, sve klauze tranzitivnosti, Cajtinova pomoćna slova i konačnu KNF. Psi je konjunkcija prikazanih `ENC(PHI_FLAT)`, `ENC(C)` i `TR`.

Samo generisanje KNF, bez instaliranog rešavača:

```sh
python ackermann_sat.py "a=b -> f(a)=f(b)" --cnf-only --dimacs formula.cnf
```

## Podržani jezik

Formule su proizvoljne iskazne kombinacije jednakosti između baznih terama. Nema promenljivih, kvantifikatora, dodatnih predikata ni aritmetičkih operacija. Imena poput `x` i `y` u ovom jeziku označavaju konstante. Različita imena ne moraju označavati različite elemente domena. Čak su i `0` i `1`, ako ih koristiš, neinterpretirane konstante: formula `0=1` je zadovoljiva.

| Značenje | Osnovni zapis | Dodatni zapisi |
| --- | --- | --- |
| Jednakost | `a = b` | `a == b` |
| Nejednakost | `a != b` | `a ≠ b` |
| Negacija | `!F` | `~F`, `¬F`, `not F` |
| Konjunkcija | `F & G` | `F && G`, `F ∧ G`, `F and G` |
| Disjunkcija | `F \| G` | `F \|\| G`, `F ∨ G`, `F or G` |
| Implikacija | `F -> G` | `F => G`, `F → G` |
| Ekvivalencija | `F <-> G` | `F <=> G`, `F ↔ G` |
| Logičke konstante | `true`, `false` | `⊤`, `⊥` |

Prioritet, od najjačeg ka najslabijem: negacija, konjunkcija, disjunkcija, implikacija, ekvivalencija. Jednakost i nejednakost obrazuju atome. Implikacija je desno asocijativna: `A -> B -> C` znači `A -> (B -> C)`. Ostali binarni veznici parsiraju se sleva nadesno. Radi čitljivosti zagrađuj složene formule.

Termi imaju oblik `a`, `f(a)`, `h(f(a), b)` i slično. Identifikatori mogu sadržati slova, cifre i donju crtu, ali ne mogu početi cifrom, osim kada je ceo identifikator niz cifara. Rezervisane reči `and`, `or`, `not`, `true` i `false` ne koriste se kao nazivi simbola; za njih nije važna razlika između malih i velikih slova. Ostali nazivi razlikuju mala i velika slova. Svaki simbol ima jednu arnost u celoj ulaznoj formuli. Zapis `c()` tretira se kao konstanta `c`.

Zagrade grupišu formule; argumenti funkcija navode se u zagradama uz ime funkcije. Samostalno grupisanje terama, kao `(a)=b`, nije deo ove jednostavne ulazne sintakse; koristi `a=b` ili `(a=b)`. Jednakosti se ne ulančavaju: umesto `a=b=c`, napiši `a=b & b=c`.

Znak `#` započinje komentar do kraja reda. Prelomi redova ponašaju se kao razmaci; više redova nije automatski konjunkcija. Ceo ulaz predstavlja jednu formulu.

U komandnoj liniji celu formulu stavi između navodnika, jer su `&`, `|`, `<` i `>` specijalni znaci komandne ljuske. Za Unicode i duže formule najjednostavniji je UTF-8 fajl.

## Kako je izvedena redukcija

1. `collect_terms` prikuplja sve različite podterme, uključujući unutrašnje argumente.
2. `ackermann_reduce` zadržava originalne konstante i uvodi sveže konstante `__ack0`, `__ack1` itd. za složene termove. Izbegava se sudar sa svim originalnim imenima. Isti sintaksički podterm svuda dobija istu oznaku.
3. Za svaki par primena istog funkcijskog simbola dodaje se uslov jednakih rezultata pod pretpostavkom jednakih odgovarajućih argumenata. Sve argumente višearne funkcije treba porediti redom.
4. `encode_to_cnf` uvodi po jedno iskazno slovo za svaki neuređeni par različitih oznaka. Jednakost oznake sa samom sobom zamenjuje se sa `true`; simetričnost je ugrađena korišćenjem neuređenih parova.
5. Za svaku neuređenu trojku `i < j < k` generišu se sva tri uslova tranzitivnosti:

```text
(!e_ij | !e_jk | e_ik)
(!e_ij | !e_ik | e_jk)
(!e_ik | !e_jk | e_ij)
```

To je ekvivalent pune konjunkcije uslova tranzitivnosti za sve uređene trojke nakon uklanjanja tautologija i ponavljanja. Jedan uslov po neuređenoj trojci ne bi bio dovoljan.

6. Klasa `Tseitin` prevodi iskaznu strukturu `ENC(PHI_FLAT)` u KNF. Za svaki binarni veznik uvodi se pomoćno slovo i klauze koje izražavaju ekvivalenciju tog slova sa odgovarajućom potformulom. Negacija se predstavlja promenom znaka literala. Jediničnom klauzom zahteva se tačnost korena.
7. Funkcijska konzistentnost i tranzitivnost već imaju klauzalni oblik, pa se dodaju direktno. Time se izbegavaju nepotrebna pomoćna slova za te konjunkte. Dobijena KNF je ekvizadovoljiva sa formulom Psi iz teorijskog opisa.

Simboli `p1`, `p2` itd. u prikazu predstavljaju iskazna slova; brojevi u DIMACS fajlu predstavljaju njihove identifikatore. Na primer, `-1 2 0` predstavlja klauzu `!p1 | p2`. Prazna konjunkcija predstavlja `true`, a prazna klauza `false`; oba slučaja su obrađena.

## Rekonstrukcija modela

Za odgovor SAT program uvek proverava vraćenu valuaciju na generisanoj KNF. Zatim pravi klase ekvivalencije oznaka i proverava da i tačne i netačne vrednosti slova za jednakosti odgovaraju tim klasama.

Za domen originalnog modela uzima se skup klasa. Originalna konstanta tumači se klasom svoje oznake. Funkcijski pozivi iz ulaza određuju tabelu vrednosti funkcije na odgovarajućim klasama argumenata. Proverava se da dva propisa za iste argumente daju isti rezultat. Na svim ostalim argumentima funkcija dobija podrazumevanu vrednost `0`, koja je element domena, pa je funkcija totalna.

Na kraju se originalni termi rekurzivno izračunavaju pomoću rekonstruisanih funkcija i proverava se da je cela originalna formula tačna. Opcija `--model` samo uključuje ispis modela; provera se sprovodi za svaki SAT odgovor. Za formulu `true` bez terama koristi se jednočlan domen.

## Zaseban MiniSat izvršni fajl

Ako je MiniSat instaliran nezavisno i dostupan kao izvršni fajl:

```sh
python ackermann_sat.py "a=b & f(a)!=f(b)" --backend minisat
```

Možeš navesti i punu putanju:

```sh
python ackermann_sat.py --file examples/02_zadovoljiva.txt --backend minisat --minisat /putanja/do/minisat --model
```

Program pravi privremeni DIMACS fajl, pokreće `minisat input.cnf result.txt` i čita rezultat. Standardni MiniSat kodovi 10 i 20 označavaju SAT i UNSAT i ne tretiraju se kao greške. `INDET`/`UNKNOWN` je zaseban ishod; prekid, neispravan izlaz ili neuspešno pokretanje ne proglašavaju se za UNSAT.

Za nezavisno ručno pokretanje nad izvezenom instancom:

```sh
minisat formula.cnf odgovor.txt
```

## JSON izvoz

JSON sadrži originalnu formulu, mapiranje podterama na oznake, spljoštenu formulu, uslove konzistentnosti, njihovo iskazno kodiranje, tabelu iskaznih slova, konačne klauze, statistiku i, posle rešavanja, status i model.

Polje `psi` predstavlja celu iskaznu formulu kao konjunkciju svih formula u `conjuncts` i svih klauza u `transitivity_clauses`. Svaka lista celih brojeva u tom drugom polju predstavlja jednu disjunkciju literala. Prazna lista konjunkata/klauza znači da nema dodatnih uslova. JSON ključevi identifikatora iskaznih slova su stringovi zbog JSON formata.

## Testovi

Osnovni testovi koriste samo izvršnu zavisnost PySAT i standardni `unittest`:

```sh
python -m unittest -v
```

Obuhvaćeni su parser, arnosti, prioritet veznika, sveže oznake, sve tri tranzitivne klauze, tablice istinitosti svih Cajtinovih kodiranja, logičke konstante, poznate zadovoljive i nezadovoljive formule, ciklusi, rekonstrukcija modela, DIMACS, JSON i komandna linija.

Testovi uključuju 250 deterministički generisanih formula koje se porede sa nezavisnom iscrpnom pretragom particija podterama. Ta pretraga ne koristi SAT niti Akermanovu redukciju.

Za dodatnih 500 deterministički generisanih formula, uključujući ugnježdene i binarne funkcije, instaliraj opcioni kontrolni rešavač:

```sh
python -m pip install -r requirements-dev.txt
python -m unittest -v
```

Originalne formule se tada direktno prevode u Z3 teoriju neinterpretiranih funkcija i rezultat se poredi sa našom redukcijom i MiniSat-om. Bez instaliranog Z3 taj jedan test biće preskočen. Z3 se nikada ne poziva iz glavnog programa.

**Provera ove podele.** Svih šest priloženih primera dalo je identične DIMACS klauze, prikaz koraka i sadržaj JSON-a kao original (izuzimajući merenje vremena). U ovoj proveri sistemska biblioteka Z3 rešila je generisane klauze; SAT modeli su rekonstruisani i provereni nad polaznim formulama. Ishodi za dodatnih 250 formula poklopili su se sa iscrpnom pretragom particija. Prošlo je i svih 13 originalnih testova koji ne zahtevaju dodatne Python pakete. PySAT i Python paket za Z3 nisu bili dostupni za pokretanje celog originalnog skupa od 22 testa u ovom okruženju. Za pokretanje tog skupa lokalno koristi komande iznad.

## Korišćenje iz Pythona i ograničenja

Za korišćenje iz drugog Python programa, uvezi modul `ackermann_sat`, parsiraj tekst pomoću `parse_formula`, pozovi `reduce_formula`, zatim `solve_pysat` i, za SAT rezultat, `reconstruct_model`. Pomoćne AST klase pretpostavljaju dobro formirane formule; `parse_formula` proverava sintaksu i doslednost arnosti ulaza.

Implementacija namerno neposredno prati dokaz. Za `N` oznaka uvodi `N(N-1)/2` slova za jednakosti i `N(N-1)(N-2)/2` klauza tranzitivnosti. Taj kubni rast ograničava veličinu praktično obradivih primera. Parser i obilasci su rekurzivni, pa ekstremno duboko ugnježdene formule nailaze na Pythonovo ograničenje rekurzije. `--show-steps` može dati veoma dugačak izlaz.

Izlazni kod glavnog programa je 0 za uspešno završen SAT/UNSAT ili samo generisanje KNF, 2 za grešku, 3 za UNKNOWN i 130 za korisnički prekid. Ishod SAT/UNSAT razlikuje se ispisom `REZULTAT` ili poljem `result.status` u JSON fajlu.

## Dokumentacija zavisnosti

- PySAT instalacija: https://pysathq.github.io/installation/
- PySAT API i `Minisat22`: https://pysathq.github.io/docs/html/api/solvers.html
- MiniSat izvorni kod komandnog interfejsa: https://github.com/niklasso/minisat/blob/master/minisat/simp/Main.cc

Teorijska osnova ostaje ista kao u seminarskom: eliminacija funkcija uz funkcijsku konzistentnost, kodiranje jednakosti uz tranzitivnost i ekvizadovoljiva Cajtinova transformacija.
