// dashboard/frontend/src/pages/AuthPage.tsx
import { useState, useRef } from "react";
import { useNavigate } from "react-router-dom";
import { toast } from "sonner";
import { useAuthStore } from "@/stores/authStore";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { executeQuery } from "@/lib/graphql-client";
import ReCAPTCHA from "react-google-recaptcha";

const LOGIN_MUTATION = `
  mutation Login($username: String!, $password: String!, $captchaToken: String!) {
    login(username: $username, password: $password, captchaToken: $captchaToken) {
      token
      refreshToken
      user { id username email status }
    }
  }
`;

const REGISTER_MUTATION = `
  mutation Register($username: String!, $email: String!, $password: String!, $captchaToken: String!) {
    register(username: $username, email: $email, password: $password, captchaToken: $captchaToken) {
      message
    }
  }
`;

export function AuthPage() {
  const [isLogin, setIsLogin] = useState(true);
  const [username, setUsername] = useState("");
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);
  const [captchaToken, setCaptchaToken] = useState<string | null>(null);
  const captchaRef = useRef<ReCAPTCHA>(null);
  const [registerSuccess, setRegisterSuccess] = useState(false);

  const RECAPTCHA_SITE_KEY = import.meta.env.VITE_RECAPTCHA_SITE_KEY;

  const { setAuth } = useAuthStore();
  const navigate = useNavigate();

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setError("");
    setLoading(true);

    try {
      if (isLogin) {
        const result = await executeQuery<{
          login: {
            token: string;
            refreshToken: string;
            user: { id: string; username: string; email: string };
          };
        }>(LOGIN_MUTATION, {
          username,
          password,
          captchaToken: captchaToken || "",
        });
        setAuth(result.login.token, result.login.refreshToken, result.login.user);
        navigate("/");
      } else {
        await executeQuery<{ register: { message: string } }>(
          REGISTER_MUTATION,
          { username, email, password, captchaToken: captchaToken || "" },
        );
        setRegisterSuccess(true);
      }
    } catch (err: unknown) {
      const msg = (
        err instanceof Error ? err.message : "Authentication failed"
      ).replace(/^GraphQL Error:\s*/i, "");
      setError(msg);
      toast.error(isLogin ? "Login failed" : "Registration failed", {
        description: msg,
      });
    } finally {
      setLoading(false);
      captchaRef.current?.reset();
      setCaptchaToken(null);
    }
  };

  if (registerSuccess) {
    return (
      <div className="min-h-screen flex items-center justify-center bg-background">
        <div className="w-full max-w-md p-8 space-y-6 bg-card rounded-lg border text-center">
          <h1 className="text-2xl font-bold">Registration Submitted</h1>
          <p className="text-muted-foreground">
            Thank you for registering! An administrator will review your account
            and contact you.
          </p>
          <Button
            onClick={() => {
              setRegisterSuccess(false);
              setIsLogin(true);
            }}
          >
            Back to Login
          </Button>
        </div>
      </div>
    );
  }

  return (
    <div className="min-h-screen flex items-center justify-center bg-background">
      <div className="w-full max-w-md p-8 space-y-6 bg-card rounded-lg border">
        <h1 className="text-2xl font-bold text-center">
          {isLogin ? "Login" : "Register"}
        </h1>

        <form onSubmit={handleSubmit} className="space-y-4">
          <Input
            placeholder="Username"
            value={username}
            onChange={(e) => setUsername(e.target.value)}
            required
          />

          {!isLogin && (
            <Input
              type="email"
              placeholder="Email"
              value={email}
              onChange={(e) => setEmail(e.target.value)}
              required
            />
          )}

          <Input
            type="password"
            placeholder="Password"
            value={password}
            onChange={(e) => setPassword(e.target.value)}
            required
          />

          {RECAPTCHA_SITE_KEY && (
            <ReCAPTCHA
              ref={captchaRef}
              sitekey={RECAPTCHA_SITE_KEY}
              onChange={(token) => setCaptchaToken(token)}
              onExpired={() => setCaptchaToken(null)}
            />
          )}

          {error && <p className="text-red-500 text-sm">{error}</p>}

          <Button
            type="submit"
            className="w-full"
            disabled={loading || (!!RECAPTCHA_SITE_KEY && !captchaToken)}
          >
            {loading ? "Loading..." : isLogin ? "Login" : "Register"}
          </Button>
        </form>

        <p className="text-center text-sm text-muted-foreground">
          {isLogin ? "Don't have an account? " : "Already have an account? "}
          <button
            type="button"
            className="text-primary hover:underline"
            onClick={() => setIsLogin(!isLogin)}
          >
            {isLogin ? "Register" : "Login"}
          </button>
        </p>
      </div>
    </div>
  );
}
