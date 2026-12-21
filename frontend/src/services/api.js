import { createLocalService } from "./local";

export const API_URL = (import.meta.env.VITE_API_URL ?? "http://localhost:8000").replace(/\/+$/, "");
export const DATA_MODE = import.meta.env.VITE_DATA_MODE === "local" ? "local" : "api";

async function request(path, options = {}) {
  try {
    const response = await fetch(API_URL + path, {
      ...options,
      headers: { "Content-Type": "application/json", ...options.headers }
    });
    if (response.status === 204) return null;
    const body = await response.json().catch(() => null);
    if (!response.ok) {
      const detail = typeof body?.detail === "string" ? body.detail : null;
      throw new Error(detail || (response.status === 422 ? "Confira os dados da tarefa." : "Não foi possível concluir esta operação."));
    }
    return body;
  } catch (error) {
    if (error instanceof TypeError) throw new Error("Não foi possível conectar à API. Confira se o backend está rodando e se o endereço está correto.");
    throw error;
  }
}

export const remoteApi = {
  async listar() {
    const tarefas = [];
    for (let offset = 0; ; offset += 100) {
      const pagina = await request(`/tarefas/?offset=${offset}&limite=100`);
      tarefas.push(...pagina);
      if (pagina.length < 100) return tarefas;
    }
  },
  consultar: (id) => request(`/tarefas/${id}`),
  criar: (dados) => request("/tarefas/", { method: "POST", body: JSON.stringify(dados) }),
  atualizar: (id, dados) => request(`/tarefas/${id}`, { method: "PUT", body: JSON.stringify(dados) }),
  excluir: (id) => request(`/tarefas/${id}`, { method: "DELETE" }),
};

export const api = DATA_MODE === "local" ? createLocalService() : remoteApi;
