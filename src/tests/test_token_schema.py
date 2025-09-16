from auth.token_schema import TokenData

def test_token_data_model():
    data = TokenData(user_id=1, client_name="client", user_name="user", client_id=5)
    assert data.user_id == 1
    assert data.client_name == "client"

