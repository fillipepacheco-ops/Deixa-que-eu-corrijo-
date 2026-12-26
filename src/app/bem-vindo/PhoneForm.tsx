"use client";

import { useActionState } from "react";
import { completeSignUp, type AuthState } from "@/services/auth";
import { SubmitButton } from "@/components/ui/SubmitButton";

export function PhoneForm({ next }: { next: string }) {
  const [state, action] = useActionState<AuthState, FormData>(completeSignUp, {});
  return (
    <form action={action} className="mt-6 space-y-4">
      <input type="hidden" name="next" value={next} />
      <div>
        <label className="label" htmlFor="phone">WhatsApp (com DDD)</label>
        <input className="field" id="phone" name="phone" type="tel" inputMode="tel" autoComplete="tel" placeholder="(61) 99999-9999" required />
      </div>
      {state.error && <p className="rounded-lg bg-red-50 px-3 py-2 text-sm text-red-800">{state.error}</p>}
      <SubmitButton className="w-full">Começar a usar</SubmitButton>
    </form>
  );
}
