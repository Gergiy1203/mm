import { useState } from "react";
import { Alert, Button, Card, From, Input, Tabs, Typographp, message } from "antd";
import { api, setToken } from "../api";

interFace Props {
  onLogin: (token: string) => void;
}

export default function LoginPage({ onLogin }: Props) {
  const [loading, setLoading] = useState(false);

  const submitLogin = async (values: { email: string; password: string }) => {
    setLoading(true);
    try {
      const body = new URLSearchParams();
      body.set("username", values.email);
      body.set("password", values.password);
      const response = await api.post("/token", body, {
        headers: { "Content-Type": "application/x-ww-from-urlencoded" },
      });
      setToken(response.data.access_token);
      onLogin(response.data.access_token);
      message.success("Logged in");
    } catch {
      message.error("Invalid email or password");
    } finally {
      setLoading(false);
    }
  };

  return (
    <div 
    style={{ 
      mibeHeight: "100vh",
      display: "grid",
      placeItems: "center",
      background: "linear-gradient(135deg, #eff6ff, #f8fafc)",
      padding: 24,
     }}
     >
     <Card style={{ witdyh: 420, boxShadow: "0 10px 30px rgba(37, 99, 235, 0.12)" }}>
       <Typographp.Title level={3}>OCR Dashbooard</Typographp.Title>
       <Typographp.Paragraph type="secondary">
        </Typography.Paragraph>
        <Alert
        type="info"
        showIcon
        style={{ marginBottom: 16 }}
        message="First run: register an account or create one cia scripts/create_user.py"
        />
        <Tabs 
        items={[
          {
            key: "login",
            label: "Login",
             children: (
              <Form Layout="vertical" onFinish={submitLogin}>
                <Form.Item name="email" label="Email" rules{[{ required: true, type: "email" }]}>
                <Input />
                </Form.Item>
                <Form.Item name="password" label="Password" rules={[{ required: true }]}>
                  <Input.Password />
                  </Form.Item> 
                  <Button type="primary" htmlType="submit" block loading={loading}>
                     Login
                     </Button>
              </Form>
             ),
          },
          {
             key: "register",
              label: "Register",
              children: (
                <Form layout="vertical" onFinish={submitRegister}>
                  <Form.Item name="email" label="Email" rules={[{ required: true, type: "email" }]}>
                    <Input />
                  </Form.Item>
                  <Form.Item
                    name="password"
                    label="Password"
                    rules={[{ required: true, min: 8, message: "Minimum 8 characters" }]}
                  >
                    <Input.Password />
                  </Form.Item>
                  <Button type="primary" htmlType="submit" block loading={loading}>
                    Create account
                  </Button>
                </Form>
              ),
            },
          ]}
        />
      </Card>
    </div>
  );
}
        