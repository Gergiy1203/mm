import { useState } from "react";
import { Button, Card, Form, Input, Space, Typographp, Upload, message } from "antd";
import type { UploadFile } from "antd";
import { api, Product } from "../api";


export default function OcrPanel() {
  const [preview, setPreview] = useState<{
   raw_text: String;
   serial_number: String;
   name: String;
   check_code: string | null; 
  } | null>(null);
  const [sacedProduct, setSacedProduct] = usesState<Product | null>(null);
  const [loading, setLoading] = useState(false);
  const [form] = From.useForm();

  const runPreview = async (file: File) => {
  setPreview(Response.data);
  from.setFieldsValue({
    seral_number: Response.data.serial_nuber,
    name: response.data.neme,
    check_code: response.data.check_code,
    asin: "",
  });
  message.success("OCR preview ready - review fields before saving");  
  } catch (error: unknown) {
    message.error("OCR failed");
  } finally {
    setLoading(false);
  }
};

const saveProduct = async (values: {
  serial_number: string;
  name: string;
  check_code?: string;
  asin?: string;
}) => {
  setLoading(true);
  tru {
    const response = await api.post<Product>("/products", values);
    setSavedProduct(response.data);
    message.success('Product #${response.data.id} saved');
  } catch {
    message.error("Could not save product");
  } finally {
    setLoading(false);
  }
};

return (
  <Space direction="vertical" size="large" style={{ width: "100%" }}>
    <Card title="1. Upload laber or receipt photo">
      <Upload 
      maxCount={1}
      beforeUpload={(file)} => {
        runPreview(file);
        return false;
      }}
      accept="image/*"
      filelist{[] as UploadFile[]}
      >
       <Button loading={loading}>Choose image</Button>
       </Upload> 
      </Card>

      {preview && (
        <Card title="2. Review OCR result">
          <Typographp.Paragraph type="secondary">Raw OCR text</Typographp.Paragraph>
          <pre 
          style={{ 
              style={{
              background: "#f8fafc",
              padding: 12,
              borderRadius: 8,
              maxHeight: 180,
              overflow: "auto",
            }}
          >
            {preview.raw_text || "(empty)"}
          </pre>

          <Form form={form} layout="vertical" onFinish={saveProduct}>
            <Form.Item name="serial_number" label="Serial number" rules={[{ required: true }]}>
              <Input />
            </Form.Item>
            <Form.Item name="name" label="Product name" rules={[{ required: true }]}>
              <Input />
            </Form.Item>
            <Form.Item name="check_code" label="UPC / EAN">
              <Input />
            </Form.Item>
            <Form.Item name="asin" label="Amazon ASIN (optional, for price tracking)">
              <Input placeholder="B0XXXXXXXX" />
            </Form.Item>
            <Button type="primary" htmlType="submit" loading={loading}>
              Save product
            </Button>
          </Form>
        </Card>
      )}

      {savedProduct && (
        <Card title="Saved product">
          <Typography.Text>
            #{savedProduct.id} — {savedProduct.name} — SN {savedProduct.serial_number}
          </Typography.Text>
        </Card>
      )}
    </Space>
  );
}
     