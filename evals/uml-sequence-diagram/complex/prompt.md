---
name: uml-sequence-diagram-complex
description: A UML sequence diagram of a payment-demand flow across the modules of a modular monolith, with the full interaction notation (sync, async, reply, create, destroy, self, found, lost, gates, every combined fragment), module boxes, notes, numbering, highlighting, legend and light/dark mode
tags: [uml-sequence-diagram]
runs: 2
max_turns: 80
timeout_seconds: 3600
allowed_tools: [Read, Write, Edit, Bash, Glob, Grep, Skill]
---

Sto progettando il back office di un ente pubblico che gestisce concessioni (Concessioni Digitali), un monolite modulare in .NET. Mi serve il diagramma di sequenza UML, in italiano, del flusso con cui il modulo Finanza manda a un concessionario moroso un'intimazione di pagamento, per mostrare al team come i moduli collaborano.

## Regole di architettura che il diagramma deve rispettare

- Un modulo chiama un altro modulo solo attraverso la sua interfaccia pubblica (`Contracts`), e solo nel verso delle dipendenze ammesse: Finanza → Documenti, Comunicazioni, Notifiche; Comunicazioni → Documenti, Notifiche; Documenti → Notifiche; Notifiche → Piattaforma. Mai Notifiche verso gli altri moduli (salvo Piattaforma), mai Comunicazioni verso Finanza, mai Documenti verso Comunicazioni.
- Un avviso agli utenti non è una chiamata diretta a Notifiche: il modulo che lo produce scrive il messaggio nella tabella di uscita (Outbox, modulo Messaging) nella stessa transazione del proprio dato; la consegna a Notifiche avviene dopo, in modo asincrono, nello stesso processo. Il messaggio di avviso porta una chiave dell'evento (modulo, tipo, occorrenza), l'oggetto di riferimento per identificativo, una descrizione, un collegamento e gli utenti destinatari, che sceglie il produttore, non Notifiche.
- Il sistema esterno di protocollo e PEC non è integrato: lo usa l'operatore a mano, e Concessioni Digitali ne registra solo estremi ed esiti.

## Partecipanti

Raggruppati per modulo, con il nome del modulo (`Concessioni.X`) e il ruolo: Operatore (attore), Firmatario (attore), `Concessioni.Finanza` (morosità), `Concessioni.Documenti` (documentale e firma), `Concessioni.Comunicazioni`, `Concessioni.Notifiche` (Centro notifiche), `Concessioni.Messaging` (Outbox), `Concessioni.Piattaforma` (utenze), il sistema di protocollo e PEC (esterno), il server di posta (esterno).

## Il flusso

1. Lo scadere del termine di pagamento arriva a Finanza come evento temporale di cui il diagramma non mostra il mittente. Finanza chiede a Documenti di generare l'atto dal modello: Documenti crea il Documento in bozza (versione 1), che compare nel diagramma da quel momento, e risponde con il suo identificativo. Nella stessa transazione Finanza scrive in Outbox un avviso all'operatore: mostra questa scrittura come una regione che non si può interrompere.
2. La consegna di un avviso dall'Outbox a Notifiche è sempre la stessa interazione e va disegnata una volta sola come riferimento riusabile («Consegna avviso»), con un punto d'ingresso per il messaggio: Notifiche verifica con Piattaforma ciascun destinatario (ripetuto per ogni destinatario) e crea per lui una notifica «da trattare»; se la chiave è già presente non crea duplicati; se un destinatario non è fra le utenze attive lo scarta e lo registra nel log; per chi ha scelto l'email invia un messaggio al server di posta, senza attendere né tracciare un esito.
3. L'operatore verifica la bozza e avvia la richiesta di firma in Documenti, che crea la Richiesta di firma e, nella stessa transazione, scrive in Outbox l'avviso al Firmatario; segue la consegna dell'avviso.
4. Il Firmatario firma con il suo dispositivo, fuori sistema, e carica il file: Documenti registra la versione firmata (versione 2) e controlla da sé l'integrità della firma. Se invece il Firmatario rifiuta, Documenti chiude la Richiesta di firma, che termina lì, avvisa l'istruttore tramite Outbox e Notifiche, e il resto del flusso non avviene.
5. L'operatore protocolla l'atto nel sistema di protocollo e registra gli estremi sulla versione 2 in Documenti.
6. Dalla scheda della morosità l'operatore predispone la comunicazione: Finanza chiede a Comunicazioni di creare la Comunicazione passando il contesto, i destinatari proposti (il concessionario e, solo se previsto, il fideiussore) e il documento principale per identificativo e versione. Comunicazioni verifica in Documenti versione, firma e protocollo e porta la Comunicazione a «Pronta per l'invio». «Pronta» non spedisce nulla.
7. L'operatore spedisce via PEC con il sistema esterno e registra la spedizione in Comunicazioni: «Inviata, in attesa di ricevute».
8. Le ricevute di accettazione e di consegna dei destinatari arrivano in parallelo, una serie per destinatario: l'operatore le carica, Comunicazioni le conserva in Documenti come documenti immutabili e registra l'esito per destinatario. Se tutti hanno ricevuto, la Comunicazione è «Consegnata». Se un destinatario non ha ricevuto, l'esito è negativo, lo stato complessivo è «Esito negativo», Comunicazioni scrive in Outbox un avviso di anomalia a chi ha predisposto, e il reinvio è una nuova spedizione esplicita ai soli destinatari con esito negativo.
9. Finanza legge da Comunicazioni esito e ricevuta per identificativo, l'operatore qualifica la consegna come evidenza di notificazione e Finanza calcola da sé la decorrenza dei 10 giorni dalla data di consegna.

Aggiungi come note le regole che il lettore deve vedere sul diagramma: un avviso è scritto in Outbox nella stessa transazione del dato; aprire una notifica non chiude nulla, la risoluzione viene solo dal modulo di origine; Comunicazioni non dichiara mai «notificato», lo decide il procedimento; Documenti avvisa tramite Notifiche e Comunicazioni usa Documenti senza che Documenti dipenda da Comunicazioni.

## Come disegnarlo

Notazione UML 2.5 completa: linee di vita con barre di attivazione; messaggi sincroni con la loro risposta, messaggi asincroni per la consegna dall'Outbox e per la posta, messaggi a sé stessi, messaggi di creazione e di distruzione di una linea di vita, il messaggio trovato (senza mittente) del passo 1 e il messaggio perso del passo 2; frammenti combinati con operandi e guardie (`alt`, `opt`, `loop`, `par`, `break`, `critical`, `ref`) dove il flusso li richiede, con il punto d'ingresso (gate) del riferimento. Messaggi numerati, partecipanti raggruppati per modulo in riquadri, nessun dato personale, importo o nome reale.

Consegnami una sola pagina HTML autonoma, `sequence-diagram.html`, nella cartella corrente, che possa aprire direttamente dal disco nel browser, con il modello incorporato. Oltre al diagramma deve permettermi di evidenziare un partecipante e i suoi messaggi quando ci clicco sopra, e un messaggio con il suo mittente e il suo destinatario; avere una legenda della notazione; e avere un interruttore per la modalità chiara e scura.
