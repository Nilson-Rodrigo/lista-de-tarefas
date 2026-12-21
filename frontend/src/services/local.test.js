import test from "node:test";
import assert from "node:assert/strict";
import { createLocalService, STORAGE_KEY } from "./local.js";

function memoryStorage() {
  const values = new Map();
  return { getItem: key => values.get(key) ?? null, setItem: (key, value) => values.set(key, value) };
}

test("CRUD local e persistência entre instâncias", async () => {
  const storage = memoryStorage();
  const service = createLocalService(storage, () => new Date("2026-12-21T12:00:00.000Z"));
  const created = await service.criar({ titulo: "  Estudar  ", descricao: "Capítulo 1" });
  assert.equal(created.titulo, "Estudar");
  assert.equal(created.concluida, false);
  assert.equal((await createLocalService(storage).listar()).length, 1);
  assert.equal((await service.consultar(created.id)).descricao, "Capítulo 1");
  const updated = await service.atualizar(created.id, { titulo: "Revisar", descricao: null, concluida: true });
  assert.equal(updated.concluida, true);
  assert.equal((await service.consultar(created.id)).titulo, "Revisar");
  assert.equal(JSON.parse(storage.getItem(STORAGE_KEY))[0].concluida, true);
  await service.excluir(created.id);
  assert.deepEqual(await service.listar(), []);
});

test("valida títulos e informa tarefa inexistente", async () => {
  const service = createLocalService(memoryStorage());
  await assert.rejects(service.criar({ titulo: "  " }), /título/);
  await assert.rejects(service.consultar(1), /não encontrada/);
  await assert.rejects(service.atualizar(1, { titulo: "X", concluida: false }), /não encontrada/);
  await assert.rejects(service.excluir(1), /não encontrada/);
});
