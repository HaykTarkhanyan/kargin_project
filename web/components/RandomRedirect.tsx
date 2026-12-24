"use client";
import { useEffect } from "react";
import { useRouter } from "next/navigation";

export default function RandomRedirect({ ids }: { ids: string[] }) {
  const router = useRouter();
  useEffect(() => {
    router.replace(`/sketch/${ids[Math.floor(Math.random() * ids.length)]}`);
  }, [router, ids]);
  return <p className="p-10 text-center text-muted">Բացում ենք պատահական սքեթչ…</p>;
}
