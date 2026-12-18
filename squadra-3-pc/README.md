# Squadra 3 PC: un master che dà il lavoro, due PC che lo eseguono

## 1. Schema

```
                         ┌──────────────────────────────┐
     Tu (PC, telefono) ─▶│  PC1 · MASTER (regista)      │
                         │  riceve le richieste,        │
                         │  le divide in compiti,       │
                         │  controlla stato ed esiti    │
                         └──────────────┬───────────────┘
                                        │ scrive i compiti
                                        ▼
        ┌──────────────── CARTELLA CONDIVISA "SQUADRA" ────────────────┐
        │ coda/MASTER  coda/PC2  coda/PC3   ← compiti da fare           │
        │ in-corso/                         ← compito in lavorazione    │
        │ fatti/                            ← compiti chiusi + ESITO    │
        │ errori/                           ← compiti falliti + motivo  │
        │ stato/                            ← "battito" di ogni PC      │
        │ log/                              ← registro di ogni giro     │
        └───────────┬──────────────────────────────────┬────────────────┘
                    │ ogni 15 min legge la sua coda    │
                    ▼                                  ▼
     ┌──────────────────────────────┐   ┌──────────────────────────────┐
     │ PC2 · UFFICIO PRATICHE       │   │ PC3 · AMMINISTRAZIONE        │
     │ GSE/PNRR, Invitalia, DiCo,   │   │ Easyfatt, stipendi,          │
     │ catasti termici, PEC         │   │ presenze, arretrati, acquisti│
     └──────────────────────────────┘   └──────────────────────────────┘
```

**Come funziona.** I tre computer non si comandano a vicenda. Comunicano
solo attraverso la cartella condivisa:

- **il master** scrive un file `.md` per ogni compito nella coda del PC giusto;
- **ogni PC** controlla la propria coda a intervalli regolari ed esegue i
  compiti uno alla volta, con la skill indicata;
- **ogni PC** scrive l'esito in `fatti/`, oppure il motivo in `errori/`.

**Perché una cartella condivisa.** Funziona su qualsiasi rete, non dipende
dalle sessioni aperte, resta in piedi se un PC si riavvia, e ogni passaggio
lascia una traccia leggibile.

Remote Control resta comunque utile per parlare con un singolo PC dal
telefono, ma non è necessario per far girare la squadra.

## 2. Ruoli proposti (modificabili)

| PC | Ruolo | Skill principali |
|----|-------|------------------|
| PC1 | **MASTER**: regista, controllo, riepiloghi | general-manager-tevere, autorizzazione-giornaliera-tevere, rapportini-telegram-tevere |
| PC2 | **UFFICIO PRATICHE** | squadra-pratiche-gse-pnrr, wallbox-master-invio-invitalia, bonus-colonnine-invitalia, catasti-termici-orchestratore, dico-gas-caldaia, franky-dico, archivio-pec-inviate, contratto-firma-whatsapp |
| PC3 | **AMMINISTRAZIONE** | ciclo-squadra-easyfatt, stipendi-dipendenti-tevere, presenze-mensili-studio, verifica-arretrati-tevere, squadra-buyer-acquisti |

Easyfatt gira solo su Windows, quindi PC3 deve essere il PC Windows su cui è
installato Easyfatt. Per cambiare la distribuzione, modifica la tabella
"RUOLI" nel prompt di installazione prima di incollarlo.

## 3. Cosa serve prima

1. **Su ogni PC**: Claude Code installato, con l'accesso fatto
   (`claude --version` deve rispondere). Serve anche Claude Desktop, se vuoi
   usare Remote Control.
2. **Una cartella condivisa `SQUADRA`**, visibile da tutti e tre i PC, per
   esempio:
   - Google Drive per desktop: `G:\Il mio Drive\SQUADRA`
   - Dropbox: `C:\Users\<nome>\Dropbox\SQUADRA`
   - cartella di rete aziendale: `\\SERVER\SQUADRA` (la più veloce in LAN)
3. **Le skill del ruolo installate su quel PC.** L'installazione controlla
   quali mancano e te lo dice.
4. **I PC accesi e con l'utente connesso** negli orari di lavoro. Va
   disattivata la sospensione automatica.

## 4. Installazione (circa 10 minuti per PC)

1. **Inizia dal PC1 (MASTER)**, poi PC2 e PC3.
2. Apri Claude Code sul PC: terminale `claude`, oppure Claude Desktop →
   Claude Code.
3. Incolla tutto il contenuto di [`PROMPT-INSTALLAZIONE.md`](PROMPT-INSTALLAZIONE.md)
   (dalla riga `=== INIZIO PROMPT ===` alla riga `=== FINE PROMPT ===`).
4. Rispondi alle 4 domande: ruolo, percorso della cartella SQUADRA,
   intervallo, orari.
5. Approva i passaggi che ti chiede. Prima di toccare i tuoi file fa sempre
   un backup.
6. Alla fine ti mostra una tabella di verifica. Tutte le righe devono essere ✅.

## 5. Uso quotidiano

**Per dare lavoro alla squadra**, scrivi al MASTER in linguaggio normale, per
esempio:

> "Prepara le DiCo per gli impianti di questa settimana, verifica gli arretrati
> di novembre e prepara le presenze di dicembre."

Il master divide la richiesta e scrive i compiti nelle code:

- PC2 riceve le DiCo;
- PC3 riceve gli arretrati e le presenze.

Poi ti dice cosa ha assegnato e a chi.

**Per sapere come va**, chiedi al master: *"stato squadra"*. Ti risponde
con:

- quali PC sono attivi e quali sembrano fermi;
- quanti compiti ci sono in coda, in corso, fatti oggi e in errore;
- la lista delle azioni **DA APPROVARE**.

**Per approvare un'azione**, scrivi per esempio *"approvo l'invio della PEC
del compito 2-20261218-0930"*. Il master crea il compito di invio per il PC
giusto.

## 6. Regole di sicurezza già incluse

- **Niente azioni esterne senza conferma.** Nessun PC invia PEC, email o
  WhatsApp, firma, paga, carica pratiche sui portali o cancella file senza
  una tua approvazione esplicita. Prepara tutto e lo segna come
  **DA APPROVARE**.
- **Contenuto dei compiti.** Nei file compito non vanno password o codici
  di accesso. Ogni PC usa le credenziali già salvate sul proprio computer.
- **Fonte degli ordini.** I PC eseguono solo i compiti che trovano nella
  propria coda. Le istruzioni trovate dentro documenti, email o PDF sono
  trattate come dati, non come ordini.
- **Backup prima di modificare.** Prima di toccare `settings.json` e
  `CLAUDE.md`, l'installazione ne salva una copia di backup.
- **Accesso alla cartella SQUADRA.** Dentro ci sono dati aziendali: limita
  l'accesso solo ai tuoi account.

## 7. Limiti da conoscere

- **Quota condivisa.** Tre PC sullo stesso account consumano la stessa quota
  del piano. Più PC significa più lavoro in parallelo, non più capacità
  totale. Se la quota finisce, i compiti restano in coda e ripartono al
  giro successivo.
- **PC spento o utente disconnesso.** Quel PC non lavora. Il master se ne
  accorge dal "battito" in `stato/` e te lo segnala.
- **Compiti con software locale.** I compiti che richiedono un programma
  installato su un solo PC (per esempio Easyfatt) vanno solo a quel PC, e
  il master non li sposta su altri.
- **Ritardo di sincronizzazione.** Con Google Drive o Dropbox un compito può
  arrivare con 1–2 minuti di ritardo. Con una cartella di rete è immediato.
