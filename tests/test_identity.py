import asyncio

from ciani.identity import (
    Identity,
    LayeredIdentityProvider,
    Treatment,
    builtin_identities,
)


def make(essence="E", treatments=None, development=""):
    return Identity(
        id="x", essence=essence, treatments=treatments or {}, development=development
    )


class StaticProvider:
    def __init__(self, identity):
        self._identity = identity

    async def get(self, identity_id):
        return self._identity


class BrokenProvider:
    async def get(self, identity_id):
        raise ConnectionError("base de datos caída")


def test_compose_without_treatment_is_only_essence():
    assert make().compose() == "E"


def test_compose_puts_treatment_after_essence():
    identity = make(treatments={Treatment.PERSONAL: "P"})
    assert identity.compose(Treatment.PERSONAL) == "E\n\nP"


def test_builtin_has_ciani_with_both_treatments():
    provider = builtin_identities()
    ciani = asyncio.run(provider.get("ciani"))
    assert ciani is not None
    assert set(ciani.treatments) == {Treatment.PERSONAL, Treatment.WORK}
    assert asyncio.run(provider.get("nadie")) is None


def test_extension_overrides_treatments_but_not_essence():
    core = StaticProvider(make("núcleo", {Treatment.PERSONAL: "viejo"}))
    ext = StaticProvider(make("otra", {Treatment.PERSONAL: "nuevo"}, development="D"))
    result = asyncio.run(LayeredIdentityProvider(core, ext).get("x"))
    assert result is not None
    assert result.essence == "núcleo"
    assert result.treatments[Treatment.PERSONAL] == "nuevo"
    assert result.development == "D"


def test_core_alone_when_extension_fails():
    core = StaticProvider(make("núcleo"))
    result = asyncio.run(LayeredIdentityProvider(core, BrokenProvider()).get("x"))
    assert result is not None
    assert result.essence == "núcleo"


def test_extension_used_when_core_does_not_know_identity():
    ext = StaticProvider(make("hermana"))
    result = asyncio.run(LayeredIdentityProvider(StaticProvider(None), ext).get("x"))
    assert result is not None
    assert result.essence == "hermana"
