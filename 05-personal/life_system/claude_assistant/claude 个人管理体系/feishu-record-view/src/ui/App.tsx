import React, { useEffect, useState } from 'react';
import { bitable } from '@lark-base-open/js-sdk';

type RecordInfo = {
  recordId: string;
  fields: Record<string, unknown>;
};

export default function App(): JSX.Element {
  const [ready, setReady] = useState(false);
  const [record, setRecord] = useState<RecordInfo | null>(null);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    // 初始化：等待 SDK 就绪，并获取当前选中的记录
    (async () => {
      try {
        await bitable.base.ready();
        setReady(true);

        const selection = await bitable.base.getSelection();
        if (!selection?.tableId || !selection?.recordId) {
          setError('未选中记录或表信息不可用');
          return;
        }

        const table = await bitable.base.getTableById(selection.tableId);
        const r = await table.getRecordById(selection.recordId);
        setRecord({ recordId: selection.recordId, fields: r?.fields ?? {} });
      } catch (e: any) {
        setError(e?.message ?? String(e));
      }
    })();
    // 监听选中变化（如在表格中切换到其他记录）
    const off = bitable.base.onSelectionChange(async () => {
      try {
        const selection = await bitable.base.getSelection();
        if (!selection?.tableId || !selection?.recordId) {
          setRecord(null);
          return;
        }
        const table = await bitable.base.getTableById(selection.tableId);
        const r = await table.getRecordById(selection.recordId);
        setRecord({ recordId: selection.recordId, fields: r?.fields ?? {} });
      } catch (e: any) {
        setError(e?.message ?? String(e));
      }
    });
    return () => {
      off?.();
    };
  }, []);

  const handleUpdate = async () => {
    try {
      const selection = await bitable.base.getSelection();
      if (!selection?.tableId || !selection?.recordId) return;
      const table = await bitable.base.getTableById(selection.tableId);
      await table.setRecord(selection.recordId, {
        fields: {
          UpdatedAt: new Date().toISOString()
        }
      });
      const r = await table.getRecordById(selection.recordId);
      setRecord({ recordId: selection.recordId, fields: r?.fields ?? {} });
    } catch (e: any) {
      setError(e?.message ?? String(e));
    }
  };

  return (
    <div style={{ fontFamily: 'Inter, system-ui, -apple-system', padding: 16 }}>
      <h2>记录视图扩展示例</h2>
      {!ready && <p>初始化中...</p>}
      {error && (
        <p style={{ color: 'red' }}>错误：{error}</p>
      )}
      {record ? (
        <div>
          <div style={{ marginBottom: 8 }}>记录 ID：{record.recordId}</div>
          <pre style={{ background: '#f6f8fa', padding: 12, borderRadius: 6, overflow: 'auto' }}>
            {JSON.stringify(record.fields, null, 2)}
          </pre>
          <button onClick={handleUpdate}>写入 UpdatedAt 字段</button>
        </div>
      ) : (
        <p>请选择一条记录以查看详情。</p>
      )}
    </div>
  );
}


