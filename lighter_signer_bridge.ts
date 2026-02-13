/**
 * Signer bridge for Python: reads JSON from stdin, runs createOrder or closeAll, writes JSON to stdout.
 * Run from project root: bun run lighter_signer_bridge.ts
 * stdin: { "action": "createOrder" | "closeAll", "account": { "apiKey", "accountIndex" }, "params": { "symbol", "side", "quantity" } }
 */
import { createPosition } from "./createPosition";
import { cancelAllOrders } from "./cancelOrder";

type Account = { apiKey: string; accountIndex: string };
type CreateOrderParams = { symbol: string; side: "LONG" | "SHORT"; quantity: number };

async function main() {
  let input = "";
  for await (const chunk of console.stdin) {
    input += chunk;
  }
  const body = JSON.parse(input) as {
    action: "createOrder" | "closeAll";
    account: Account;
    params?: CreateOrderParams;
  };

  const account: Account = body.account;
  const accountForSdk = {
    ...account,
    name: "",
    modelName: "",
    invocationCount: 0,
    id: "",
  };

  try {
    if (body.action === "createOrder") {
      const { symbol, side, quantity } = body.params!;
      await createPosition(accountForSdk as any, symbol, side, quantity);
      console.log(JSON.stringify({ ok: true, result: `Position opened for ${quantity} ${symbol}` }));
    } else if (body.action === "closeAll") {
      await cancelAllOrders(accountForSdk as any);
      console.log(JSON.stringify({ ok: true, result: "All positions closed" }));
    } else {
      console.log(JSON.stringify({ ok: false, error: `Unknown action: ${(body as any).action}` }));
    }
  } catch (err: any) {
    console.log(JSON.stringify({ ok: false, error: err?.message || String(err) }));
  }
}

main();
