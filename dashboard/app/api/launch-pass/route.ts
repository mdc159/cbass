import { NextResponse } from "next/server"

// Issues the "cbass_launch" cookie that lets dashboard cards sign you in to
// each service (checked by cookie-proxy). Cookies ignore ports, so one cookie
// set here on the tailnet host covers every service. Only issued after the
// caller proves a valid Supabase session.
const COOKIE = "cbass_launch"
const MAX_AGE = 60 * 60 * 24 * 30

export async function POST(request: Request) {
  const secret = process.env.CBASS_LAUNCH_SECRET
  if (!secret) return NextResponse.json({ error: "launch not configured" }, { status: 503 })

  const auth = request.headers.get("authorization") || ""
  if (!auth.startsWith("Bearer ")) return NextResponse.json({ error: "unauthorized" }, { status: 401 })

  const res = await fetch(`${process.env.NEXT_PUBLIC_SUPABASE_URL}/auth/v1/user`, {
    headers: { apikey: process.env.NEXT_PUBLIC_SUPABASE_ANON_KEY!, authorization: auth },
    cache: "no-store",
  })
  if (!res.ok) return NextResponse.json({ error: "unauthorized" }, { status: 401 })

  const out = NextResponse.json({ ok: true })
  out.cookies.set(COOKIE, secret, { httpOnly: true, secure: true, sameSite: "lax", path: "/", maxAge: MAX_AGE })
  return out
}

export async function DELETE() {
  const out = NextResponse.json({ ok: true })
  out.cookies.set(COOKIE, "", { httpOnly: true, secure: true, sameSite: "lax", path: "/", maxAge: 0 })
  return out
}
