---
name: uml-sequence-diagram-easy
description: The sequence diagram of one request through a short TypeScript call chain, with replies and one alternative
tags: [uml-sequence-diagram]
runs: 3
max_turns: 40
timeout_seconds: 900
allowed_tools: [Read, Write, Edit, Bash, Glob, Grep, Skill]
---

I am documenting how our order API serves `GET /orders/:id`. Draw the UML sequence diagram of one such request, from the code below.

```typescript
// order-controller.ts
export class OrderController {
  constructor(private service: OrderService) {}
  async get(req: Request, res: Response): Promise<void> {
    const order = await this.service.find(req.params.id);
    if (!order) { res.status(404).send(); return; }
    res.json(order);
  }
}

// order-service.ts
export class OrderService {
  constructor(private repository: OrderRepository) {}
  find(id: string): Promise<Order | undefined> { return this.repository.byId(id); }
}

// order-repository.ts
export class OrderRepository {
  constructor(private db: Database) {}
  async byId(id: string): Promise<Order | undefined> {
    const row = await this.db.query('select * from orders where id = $1', [id]);
    return row ? toOrder(row) : undefined;
  }
}
```

The request comes from a client. Show each call with its return, and the two outcomes (order found, order missing) as alternatives.

Deliver one self-contained HTML page named `sequence-diagram.html` in the current folder that I can open straight from disk in a browser, with the standard UML notation and a switch for light and dark mode.
