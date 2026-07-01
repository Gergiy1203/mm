import { useEffect, useState } from "react";
import { Button, Space, Table, Tag, message } from "antd";
import { api, EmailItem } from "../api";

export default function EmailPanel() {
  const [emails, setEmails] = useState<EmailItem[]>([]);
  const [loading, setLoading] = useState(false);

  const fetchEmails = async () => {
    const response = await api.get<EmailItem[]>("/emails");
    setEmails(response.data);
  };

  useEffect(() => {
    fetchEmails().catch(() => message.error("Could not load emails"));
  }, []);

  const syncEmails = async () => {
    setLoading(true);
    try {
      const response = await api.post("/emails/sync");
      message.success(`Synced ${response.data.synced}, skipped ${response.data.skipped}`);
      await fetchEmails();
    } catch (error: unknown) {
      message.error("Email sync failed — check IMAP settings in .env");
    } finally {
      setLoading(false);
    }
  };

  const toggleProcessed = async (uid: string, current: boolean) => {
    await api.post(`/emails/${encodeURIComponent(uid)}/mark`, null, {
      params: { processed: !current },
    });
    await fetchEmails();
  };

  return (
    <Space direction="vertical" style={{ width: "100%" }}>
      <Button type="primary" onClick={syncEmails} loading={loading}>
        Sync mailbox
      </Button>
      <Table
        rowKey="uid"
        dataSource={emails}
        columns={[
          { title: "From", dataIndex: "from_addr" },
          { title: "Subject", dataIndex: "subject" },
          {
            title: "Received",
            dataIndex: "received_at",
            render: (value: string | null) => (value ? new Date(value).toLocaleString() : "—"),
          },
          {
            title: "Status",
            dataIndex: "processed",
            render: (processed: boolean) =>
              processed ? <Tag color="green">Processed</Tag> : <Tag color="volcano">New</Tag>,
          },
          {
            title: "Action",
            render: (_: unknown, record: EmailItem) => (
              <Button onClick={() => toggleProcessed(record.uid, record.processed)}>
                {record.processed ? "Unmark" : "Mark processed"}
              </Button>
            ),
          },
        ]}
      />
    </Space>
  );
}
