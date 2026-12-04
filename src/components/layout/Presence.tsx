"use client";

import { useEffect } from "react";
import { createClient } from "@/lib/supabase/client";

/**
 * "Estou usando o app": avisa o banco a cada minuto enquanto a tela está aberta
 * e visível. É o que a aba Gestão mostra como "online agora" e "último acesso".
 */
export function Presence() {
  useEffect(() => {
    const supabase = createClient();
    const ping = () => {
      if (document.visibilityState === "visible") void supabase.rpc("touch_presence").then(() => undefined, () => undefined);
    };
    ping();
    const t = setInterval(ping, 60_000);
    document.addEventListener("visibilitychange", ping);
    return () => {
      clearInterval(t);
      document.removeEventListener("visibilitychange", ping);
    };
  }, []);
  return null;
}
