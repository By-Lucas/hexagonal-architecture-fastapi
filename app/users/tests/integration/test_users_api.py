"""Testes de integração da API de usuários (provedor em memória)."""

from __future__ import annotations

import pytest
from httpx import AsyncClient


@pytest.mark.integration
class TestUsersApi:
    async def test_full_user_flow(self, memory_client: AsyncClient) -> None:
        # cria empresa
        resp = await memory_client.post(
            "/api/v1/companies",
            json={"legal_name": "TK Global LTDA", "cnpj": "11.222.333/0001-81"},
        )
        assert resp.status_code == 201
        company_id = resp.json()["data"]["id"]

        # cria usuário
        resp = await memory_client.post(
            "/api/v1/users",
            json={
                "full_name": "Lucas Silva",
                "email": "lucas@example.com",
                "cpf": "529.982.247-25",
                "company_id": company_id,
            },
        )
        body = resp.json()
        assert resp.status_code == 201
        assert body["success"] is True
        assert body["data"]["cpf"] == "52998224725"
        user_id = body["data"]["id"]

        # consulta por id
        resp = await memory_client.get(f"/api/v1/users/{user_id}")
        assert resp.status_code == 200

        # desativa e reativa
        resp = await memory_client.post(f"/api/v1/users/{user_id}/deactivate")
        assert resp.json()["data"]["is_active"] is False
        resp = await memory_client.post(f"/api/v1/users/{user_id}/activate")
        assert resp.json()["data"]["is_active"] is True

        # lista usuários da empresa
        resp = await memory_client.get(f"/api/v1/companies/{company_id}/users")
        assert resp.json()["meta"]["total"] == 1

    async def test_invalid_cpf_returns_422(self, memory_client: AsyncClient) -> None:
        resp = await memory_client.post(
            "/api/v1/users",
            json={"full_name": "Lucas Silva", "email": "a@b.com", "cpf": "123"},
        )
        assert resp.status_code == 422
        assert resp.json()["errors"][0]["code"] == "INVALID_CPF"

    async def test_duplicate_email_returns_409(self, memory_client: AsyncClient) -> None:
        payload = {
            "full_name": "Lucas Silva",
            "email": "dup@example.com",
            "cpf": "529.982.247-25",
        }
        await memory_client.post("/api/v1/users", json=payload)
        payload["cpf"] = "168.995.350-09"
        resp = await memory_client.post("/api/v1/users", json=payload)
        assert resp.status_code == 409
        assert resp.json()["errors"][0]["code"] == "EMAIL_ALREADY_EXISTS"

    async def test_assign_to_inactive_company_returns_422(self, memory_client: AsyncClient) -> None:
        resp = await memory_client.post(
            "/api/v1/companies",
            json={"legal_name": "Inactive LTDA", "cnpj": "11.222.333/0001-81"},
        )
        company_id = resp.json()["data"]["id"]
        await memory_client.post(f"/api/v1/companies/{company_id}/deactivate")

        resp = await memory_client.post(
            "/api/v1/users",
            json={"full_name": "Lucas Silva", "email": "x@y.com", "cpf": "529.982.247-25"},
        )
        user_id = resp.json()["data"]["id"]

        resp = await memory_client.post(f"/api/v1/users/{user_id}/company/{company_id}")
        assert resp.status_code == 422
        assert resp.json()["errors"][0]["code"] == "INACTIVE_COMPANY"
