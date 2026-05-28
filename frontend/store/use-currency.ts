"use client";

import { create } from "zustand";

type CurrencyState = {
  currency: string;
  setCurrency: (currency: string) => void;
};

export const useCurrency = create<CurrencyState>((set) => ({
  currency: "USD",
  setCurrency: (currency) => set({ currency })
}));
