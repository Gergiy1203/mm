import { useState } from "react";
import { Button, Card, Form, Input, Space, Table, message } from "antd";
import { api, PricePoint } from "../api";

export default function PricePanel() {
  const [rows, setRows] = useState<PricePoint[]>([]);
  const [loading, setLoading] = useState(false);

  const search = async (values: { q: string; asin?: string }) => {
    setLoading(true);
    try {
      const response = await api.get<PricePoint[]>("/prices/history", {
        params: { q: values.q, asin: values.asin || undefined },
      });
      setRows(response.data);
      if (response.data.length === 0) {
        message.info("No price history found");
      }
    } catch {
      message.error("Price lookup failed — add ASIN or configure KEEPA_API_KEY");
    } finally {
      setLoading(false);
    }
  };

  return (
    <Space direction="vertical" size="large" style={{ width: "100%" }}>
      <Card title="Price history (Keepa)">
        <Form layout="inline" onFinish={search}>
          <Form.Item name="q" label="Product name" rules={[{ required: true }]}>
            <Input placeholder="Product name" />
          </Form.Item>
          <Form.Item name="asin" label="ASIN">
            <Input placeholder="B0XXXXXXXX" />
          </Form.Item>
          <Button type="primary" htmlType="submit" loading={loading}>
            Fetch
          </Button>
        </Form>
      </Card>

      <Table
        rowKey={(row) => row.date}
        dataSource={rows}
        columns={[
          {
            title: "Date",
            dataIndex: "date",
            render: (value: string) => new Date(value).toLocaleDateString(),
          },
          {
            title: "Retail",
            dataIndex: "retail",
            render: (value: number | null) => (value != null ? `$${value.toFixed(2)}` : "—"),
          },
          { title: "Source", dataIndex: "source" },
        ]}
      />
    </Space>
  );
}
