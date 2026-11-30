---
name: uml-sequence-diagram-medium
description: A deadline notice in a modular monolith, from a scenario in prose, with module boxes, an outbox, alternatives, options and notes
tags: [uml-sequence-diagram]
runs: 2
max_turns: 60
timeout_seconds: 1800
allowed_tools: [Read, Write, Edit, Bash, Glob, Grep, Skill]
---

Sto progettando il back office di un ente pubblico che gestisce concessioni (Concessioni Digitali), un monolite modulare. Mi serve il diagramma di sequenza UML, in italiano, di come un avviso di scadenza arriva a un operatore e viene risolto.

## Regole

- Un modulo chiama un altro modulo solo attraverso la sua interfaccia pubblica. Notifiche non chiama mai gli altri moduli, salvo Piattaforma.
- Un avviso non è una chiamata diretta a Notifiche: il modulo che lo produce lo scrive nella tabella di uscita (Outbox) nella stessa transazione del proprio dato; la consegna a Notifiche avviene dopo, in modo asincrono. L'avviso porta una chiave dell'evento e gli utenti destinatari, che sceglie il produttore.

## Partecipanti

Raggruppati per modulo: `Scheduler` (lavori pianificati, nel processo), `Scadenzario`, `Outbox` (modulo Messaging), `Notifiche` (Centro notifiche), `Piattaforma` (utenze), `Operatore` (attore).

## Il flusso

1. Il lavoro pianificato dello Scadenzario parte da solo, a orario: nel diagramma non ha un mittente. Lo Scadenzario rileva una scadenza che raggiunge la soglia.
2. Lo Scadenzario individua i destinatari con le proprie regole e scrive l'avviso in Outbox, nella stessa transazione.
3. L'Outbox consegna l'avviso a Notifiche, che crea una notifica «da trattare» per ciascun destinatario. Se la chiave è già presente, non crea duplicati. Se un destinatario non è fra le utenze attive di Piattaforma, lo scarta e lo registra nel log; gli altri ricevono.
4. L'operatore vede il numero di notifiche non lette, apre la notifica (che diventa «letta») e dal collegamento raggiunge la scadenza.
5. L'operatore aggiorna la scadenza nello Scadenzario, che scrive in Outbox la risoluzione con la stessa chiave; l'Outbox la consegna a Notifiche, che porta la notifica a «non più da trattare».

Aggiungi come nota che aprire una notifica non chiude nulla: la risoluzione viene solo dal modulo di origine.

Usa messaggi numerati, riquadri per modulo, frammenti `alt` e `opt` per le varianti, e distingui i messaggi sincroni con la loro risposta da quelli asincroni.

Consegnami una sola pagina HTML autonoma, `sequence-diagram.html`, nella cartella corrente, che possa aprire direttamente dal disco nel browser. Deve evidenziare un partecipante e i suoi messaggi quando ci clicco sopra, avere una legenda della notazione e un interruttore per la modalità chiara e scura.
