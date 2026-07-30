-- BEGIN IMMUTABLE: pobierz_parametr
FUNCTION pobierz_parametr (
    p_parametr_nazwa IN VARCHAR2
) RETURN VARCHAR2 IS
    l_wartosc VARCHAR2(4000);
BEGIN
    SELECT wartosc INTO l_wartosc FROM AP_API_OPENAI_STALE WHERE parametr = p_parametr_nazwa;
    RETURN l_wartosc;

EXCEPTION
    WHEN OTHERS THEN
        RETURN NULL;
END;
-- END IMMUTABLE: pobierz_parametr

-- BEGIN IMMUTABLE: LAUNCH_API
PROCEDURE LAUNCH_API  (
    P_ENDPOINT_IN  IN VARCHAR2,
    P_REQUEST_IN   IN CLOB,  
    P_HTTP_METHOD_IN  IN VARCHAR2 DEFAULT 'GET',
    P_PARM_NAME_IN IN APEX_APPLICATION_GLOBAL.VC_ARR2,
    P_PARM_VALUE_IN IN APEX_APPLICATION_GLOBAL.VC_ARR2,
    P_RESPONSE_OUT IN OUT NOCOPY CLOB,
    P_RESPONSE_CODE_OUT IN OUT VARCHAR2
    )
AS
    l_wallet_path       AP_API_OPENAI_STALE.WARTOSC%type;
    l_wallet_pass       AP_API_OPENAI_STALE.WARTOSC%type;
    l_api_key           AP_API_OPENAI_STALE.WARTOSC%type;
    l_response          CLOB;
begin
--
-- POBRANIE PARAMETROW
--

    l_wallet_path := pobierz_parametr('WALLET_PATH');
    l_wallet_pass := pobierz_parametr('WALLET_PASSWORD');
	l_api_key := pobierz_parametr('API_KEY');

--
-- USTAWIENIE NAGLOWKOW
--

    apex_web_service.g_request_headers.delete();

	apex_web_service.g_request_headers(1).name := 'Authorization';
	apex_web_service.g_request_headers(1).value := 'Bearer ' || l_api_key;
    apex_web_service.g_request_headers(2).name := 'Content-Type';
	apex_web_service.g_request_headers(2).value := 'application/json';


--
-- NAWIAZANIE POLACZENIA
--

    l_response := apex_web_service.make_rest_request
                    (p_url => P_ENDPOINT_IN,
                        p_http_method => P_HTTP_METHOD_IN,
                        p_parm_name => P_PARM_NAME_IN,
                        p_parm_value => P_PARM_VALUE_IN,
                        p_wallet_path => 'file:' || l_wallet_path,
                        p_wallet_pwd => l_wallet_pass, 
                        p_body => P_REQUEST_IN);



    P_RESPONSE_OUT := l_response;

    P_RESPONSE_CODE_OUT := apex_web_service.g_status_code;

end;
-- END IMMUTABLE: LAUNCH_API

-- BEGIN IMMUTABLE: zaktualizujListeParametrow
PROCEDURE zaktualizujListeParametrow(   P_PARAMETR_LISTA_OUT IN OUT VARCHAR2, 
                                        P_WARTOSC_LISTA_OUT IN OUT VARCHAR2,
                                        P_PARAMETR_NAZWA_IN VARCHAR2,
                                        P_PARAMETR_WARTOSC_IN VARCHAR2)
AS
BEGIN
    IF P_PARAMETR_WARTOSC_IN is not null THEN
        IF P_WARTOSC_LISTA_OUT is not null THEN
            P_PARAMETR_LISTA_OUT := P_PARAMETR_LISTA_OUT || ':';
            P_WARTOSC_LISTA_OUT := P_WARTOSC_LISTA_OUT || ':';
        END IF;

        P_PARAMETR_LISTA_OUT := P_PARAMETR_LISTA_OUT || P_PARAMETR_NAZWA_IN;
        P_WARTOSC_LISTA_OUT := P_WARTOSC_LISTA_OUT || P_PARAMETR_WARTOSC_IN;    
    END IF;

END;
-- END IMMUTABLE: zaktualizujListeParametrow

