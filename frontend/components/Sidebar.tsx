"use client";

import Link from "next/link";
import { usePathname, useRouter } from "next/navigation";
import { clearToken } from "@/lib/api";

export default function Sidebar() {
  const pathname = usePathname();
  const router = useRouter();

  if (pathname === "/login") return null;

  function logout() {
    clearToken();
    router.push("/login");
  }

  return (
    <nav className="sidebar">
      <div className="brand">RevReply</div>
      <Link href="/conversations">Conversations</Link>
      <Link href="/settings">Automation Settings</Link>
      <Link href="/failures">Failures</Link>
      <div style={{ flex: 1 }} />
      <button className="secondary" onClick={logout}>
        Log out
      </button>
    </nav>
  );
}
