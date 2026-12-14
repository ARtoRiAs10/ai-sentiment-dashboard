# OWASP checklist — AI Sentiment Dashboard

Checked 2026-12-14. ✅ addressed · ⚠️ partial · N/A.

## A01 Broken Access Control
| API key on all but /health (prod fail-fast secret) | ✅ | `app/security.py` + config validator; frontend proxy injects server-side |
| Per-user authz/roles | ⚠️ | Single shared key (v1 scope); no tenant isolation — next increment |
| CORS wildcard/credentials | ✅ | Explicit allowlist, `allow_credentials=False`, narrow headers |

## A02 Cryptographic Failures
| Secrets in code | ✅ | env-only; no keys in repo (grep); example files are placeholders |
| TLS | ⚠️ | Terminated by Vercel/platform; backend expects HTTPS origins in prod |

## A03 Injection
| LLM prompt injection via comment text | ⚠️ | Comments are analyzed, not executed; prompts ask for JSON only and outputs are sanitised — residual risk is manipulated *scores*, accepted for a sentiment demo |
| SQLi | ✅ | SQLAlchemy parameterised queries throughout |
| XSS | ✅ | React escaping; no dangerouslySetInnerHTML; API key never reaches client JS |

## A04 Insecure Design
| LLM quota abuse | ✅ | Rate limits (global/analyze buckets) + key auth; no-key heuristic short-circuit |
| Input bounds | ✅ | text ≤5000 chars & non-blank, batch ≤100, pagination ≤200, query bounds on analytics |

## A05 Security Misconfiguration
| Docs in prod | ✅ | OpenAPI UI disabled when ENVIRONMENT=production |
| Debug/SQL echo | ✅ | `echo` tied to DEBUG (default off); structured errors |
| Containers/Vercel | ✅ | Non-root Docker images; production env enforced via config validator |

## A06 Vulnerable Components
| Backend deps | ✅ | pip-audit strict clean (upgraded pins + asyncpg) |
| Frontend prod deps | ✅ | npm audit 0 (Next 16/React 19); dev-tooling advisories tracked by Dependabot |

## A07 Identification & Authentication Failures
| Credential brute force | ⚠️ | Shared-key model + IP rate limiting; no lockout/accounts (v1 scope) |

## A08 Software & Data Integrity Failures
| LLM JSON integrity | ✅ | `_clean_result` clamps enum/scores/emotions before persistence |
| CI integrity | ✅ | Least-privilege permissions; Dependabot; Docker builds in CI |

## A09 Security Logging & Monitoring Failures
| Logging | ⚠️ | Structured logs; no per-actor audit trail (shared-key model) |

## A10 SSRF
| Outbound requests | ✅ | Only fixed OpenRouter base URL (operator env), never user-supplied URLs; frontend proxy targets operator-set `BACKEND_URL` |
