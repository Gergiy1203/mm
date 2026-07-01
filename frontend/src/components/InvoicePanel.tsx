import { useEffect, useState } from "react";
import { Button, Card, DatePicker, Form, Input, InputNumber, Select, Space, Table, message } from "antd";
import dayjs from "dayjs";
import { api, Invoice, Product } from "../api";

export default function InvoicePanel() {
  const [products, setProducts] = useState<Product[]>([]);
  const [invoices, setInvoices] = useState<Invoice[]>([]);
  const [loading, setLoading] = useState(false);

  const loadData = async () => {
    const [productsResponse, invoicesResponse] = await Promise.all([
      api.get<Product[]>("/products"),
      api.get<Invoice[]>("/invoices"),
    ]);
    setProducts(productsResponse.data);
    setInvoices(invoicesResponse.data);
  };

  useEffect(() => {
    loadData().catch(() => message.error("Could not load invoices"));
  }, []);

  const createInvoice = async (values: {
    product_id: number;
    purchase_date: dayjs.Dayjs;
    price: number;
    currency: string;
    notes?: string;
  }) => {
    setLoading(true);
    try {
      await api.post("/invoices", {
        product_id: values.product_id,
        purchase_date: values.purchase_date.toISOString(),
        price: values.price,
        currency: values.currency,
        notes: values.notes,
      });
      message.success("Invoice created and PDF saved");
      await loadData();
    } catch {
      message.error("Could not create invoice");
    } finally {
      setLoading(false);
    }
  };

  return (
    <Space direction="vertical" size="large" style={{ width: "100%" }}>
      <Card title="Create invoice">
        <Form
          layout="vertical"
          onFinish={createInvoice}
          initialValues={{ currency: "USD", purchase_date: dayjs() }}
        >
          <Form.Item name="product_id" label="Product" rules={[{ required: true }]}>
            <Select
              options={products.map((product) => ({
                value: product.id,
                label: `#${product.id} ${product.name} (${product.serial_number})`,
              }))}
            />
          </Form.Item>
          <Form.Item name="purchase_date" label="Purchase date" rules={[{ required: true }]}>
            <DatePicker style={{ width: "100%" }} />
          </Form.Item>
          <Form.Item name="price" label="Price" rules={[{ required: true }]}>
            <InputNumber min={0.01} step={0.01} style={{ width: "100%" }} />
          </Form.Item>
          <Form.Item name="currency" label="Currency" rules={[{ required: true }]}>
            <Input />
          </Form.Item>
          <Form.Item name="notes" label="Notes">
            <Input.TextArea rows={3} />
          </Form.Item>
          <Button type="primary" htmlType="submit" loading={loading}>
            Create invoice
          </Button>
        </Form>
      </Card>

      <Card title="Invoices">
        <Table
          rowKey="id"
          dataSource={invoices}
          columns={[
            { title: "ID", dataIndex: "id" },
            { title: "Product", dataIndex: "product_id" },
            {
              title: "Date",
              dataIndex: "purchase_date",
              render: (value: string) => new Date(value).toLocaleDateString(),
            },
            {
              title: "Price",
              render: (_: unknown, row: Invoice) => `${row.price} ${row.currency}`,
            },
            {
              title: "PDF",
              render: (_: unknown, row: Invoice) => (
                <Button
                  type="link"
                  onClick={async () => {
                    const response = await api.get(`/invoices/${row.id}/pdf`, {
                      responseType: "blob",
                    });
                    const url = URL.createObjectURL(response.data);
                    window.open(url, "_blank");
                  }}
                >
                  Open
                </Button>
              ),
            },
          ]}
        />
      </Card>
    </Space>
  );
}
