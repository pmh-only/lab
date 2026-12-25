"""Run with: kubectl exec -i -n authentik deployment/authentik-worker -c authentik \
-- ak shell -c 'exec(__import__("sys").stdin.read())' < authentik/tests/cap-guard.py

Checks live configuration and server validation order without testing a real
user's password, writing database records, or changing reputation/MFA devices.
"""

from types import SimpleNamespace
from unittest.mock import Mock, patch

from django.test import RequestFactory
from django.http import QueryDict
from django.contrib.auth.models import AnonymousUser
from django.utils.html import escape
from rest_framework.exceptions import ValidationError

from authentik.blueprints.models import BlueprintInstance
from authentik.core.models import User
from authentik.flows.models import FlowStageBinding
from authentik.flows.views.executor import SESSION_KEY_GET
from authentik.policies.expression.models import ExpressionPolicy
from authentik.policies.models import PolicyBinding
from authentik.policies.types import PolicyRequest
from authentik.stages.authenticator_validate.models import AuthenticatorValidateStage
from authentik.stages.authenticator_webauthn.models import AuthenticatorWebAuthnStage
from authentik.stages.prompt.models import Prompt
from authentik.stages.identification.models import IdentificationStage
from authentik.stages.identification.stage import IdentificationChallengeResponse

identification = IdentificationStage.objects.get(
    name="lab-internal-identification"
)
assert identification.password_stage is not None
assert identification.captcha_stage is not None
assert identification.captcha_stage.error_on_invalid_score
assert not identification.sources.exists()
bindings = FlowStageBinding.objects.filter(
    target__slug="lab-internal-authentication"
)
assert not bindings.filter(stage__name="cap-captcha").exists()
assert not bindings.filter(stage=identification.password_stage).exists()
assert bindings.get(stage=identification).invalid_response_action == "restart"
mfa_binding = bindings.get(stage__name="default-authentication-mfa-validation")
assert mfa_binding.invalid_response_action == "retry"
assert BlueprintInstance.objects.get(path="custom/cap.yaml").status == "successful"
assert BlueprintInstance.objects.get(path="custom/login-choice.yaml").status == "successful"
assert not bindings.filter(
    stage__name__in=["lab-login-choice", "lab-login-discord-redirect"]
).exists()
entry = FlowStageBinding.objects.filter(target__slug="default-authentication-flow")
assert set(entry.values_list("stage__name", flat=True)) == {
    "lab-auth-method-selection"
}
discord_identification = IdentificationStage.objects.get(name="lab-discord-identification")
assert discord_identification.user_fields == []
assert discord_identification.password_stage is None
assert discord_identification.captcha_stage is None
assert discord_identification.sources.filter(slug="discord", enabled=True).exists()
method_prompt = Prompt.objects.get(name="lab-authentication-method")
assert method_prompt.type == "static"
assert method_prompt.initial_value_expression
query = "next=%2F%3Freturn_probe%3D1&login_hint=test%2Buser"
method_request = RequestFactory().get("/")
method_request.session = {SESSION_KEY_GET: QueryDict(query)}
method_html = method_prompt.get_initial_value({}, AnonymousUser(), method_request)
assert method_html.count("<a ") == 3
for slug, label in (
    ("lab-internal-authentication", "Continue with Internal"),
    ("lab-passkey-authentication", "Continue with a passkey"),
    ("lab-discord-entry", "Continue with Discord"),
):
    assert f'href="/if/flow/{slug}/?{escape(query)}"' in method_html
    assert label in method_html

passkey_validation = AuthenticatorValidateStage.objects.get(name="lab-passkey-validation")
assert passkey_validation.device_classes == ["webauthn"]
assert passkey_validation.webauthn_user_verification == "required"
assert passkey_validation.not_configured_action == "deny"
assert passkey_validation.last_auth_threshold == "seconds=0"
passkey_bindings = FlowStageBinding.objects.filter(target__slug="lab-passkey-authentication")
assert list(passkey_bindings.values_list("stage__name", flat=True)) == [
    "cap-captcha",
    "lab-passkey-validation",
    "lab-passkey-deny",
    "default-authentication-login",
]
assert identification.captcha_stage.interactive
assert passkey_bindings.get(stage=identification.captcha_stage).invalid_response_action == "retry"
deny_binding = passkey_bindings.get(stage__name="lab-passkey-deny")
assert deny_binding.re_evaluate_policies and not deny_binding.evaluate_on_plan
local_account = ExpressionPolicy.objects.get(name="lab-passkey-local-account")
deny_policy = PolicyBinding.objects.get(target=deny_binding, policy=local_account)
assert deny_policy.negate and deny_policy.failure_result

setup = AuthenticatorWebAuthnStage.objects.get(name="lab-passkey-setup")
assert setup.configure_flow.authentication == "require_authenticated"
assert setup.resident_key_requirement == setup.user_verification == "required"
setup_policy = PolicyBinding.objects.get(target=setup.configure_flow, policy=local_account)
assert not setup_policy.negate and not setup_policy.failure_result

source_connections = Mock()
source_connections.filter.return_value.exists.side_effect = [False, True]
local_user = SimpleNamespace(
    is_authenticated=True,
    is_active=True,
    type="internal",
    usersourceconnection_set=source_connections,
)
policy_request = PolicyRequest(AnonymousUser())
policy_request.http_request = method_request
policy_request.http_request.user = policy_request.user
assert not local_account.passes(policy_request).passing
policy_request.context["pending_user"] = local_user
assert local_account.passes(policy_request).passing
assert not local_account.passes(policy_request).passing
source_connections.filter.assert_called_with(source__slug="discord")

user = User(username="captcha-regression-test")
view = SimpleNamespace(
    executor=SimpleNamespace(
        current_stage=identification,
        plan=SimpleNamespace(context={}),
    ),
    request=RequestFactory().post("/"),
    get_user=Mock(return_value=user),
    logger=Mock(),
)
module = "authentik.stages.identification.stage"
for token in (None, "invalid", "expired-or-replayed"):
    with (
        patch(f"{module}.verify_captcha_token", side_effect=ValidationError("Invalid CAPTCHA")),
        patch(f"{module}.authenticate") as password_check,
    ):
        try:
            IdentificationChallengeResponse(stage=view).validate(
                {"uid_field": user.username, "password": "not-a-real-password", "captcha_token": token}
            )
        except ValidationError:
            pass
        else:
            raise AssertionError("Invalid CAPTCHA accepted")
        password_check.assert_not_called()

events = []
with (
    patch(
        f"{module}.verify_captcha_token",
        side_effect=lambda *args, **kwargs: events.append("captcha") or {"success": True},
    ),
    patch(
        f"{module}.authenticate",
        side_effect=lambda *args, **kwargs: events.append("password") or None,
    ),
):
    try:
        IdentificationChallengeResponse(stage=view).validate(
            {"uid_field": user.username, "password": "wrong", "captcha_token": "test-solve"}
        )
    except ValidationError:
        pass
    else:
        raise AssertionError("Invalid password accepted")
assert events == ["captcha", "password"], events
print(
    "CAP_GUARD_PASS: CAPTCHA gates passwords and passkeys, login links preserve the return query, "
    "and passkeys are local-only."
)
