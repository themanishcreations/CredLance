"use client";

import { currencies } from "@/lib/utils";
import { useCurrency } from "@/store/use-currency";

export function CurrencySelector() {
  const { currency, setCurrency } = useCurrency();
  return (
    <select
      aria-label="Currency"
      className="h-10 rounded-md border bg-background px-3 text-sm"
      value={currency}
      onChange={(event) => setCurrency(event.target.value)}
    >
      {currencies.map((code) => (
        <option key={code} value={code}>
          {code}
        </option>
      ))}
    </select>
  );
}
