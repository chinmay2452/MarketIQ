
/*==============================================================
  MarketIQ
  PROGRAM 09: THREE-MODEL COMPARISON
  SAS Viya 2026.02

  STEP 1: CAS SESSION AND SOURCE VALIDATION
  STEP 2: MODELLING DATA WORKSPACE CREATION
==============================================================*/


/*--------------------------------------------------------------
  STEP 1: VERIFY EXISTING CAS SESSION AND SOURCE DATA
--------------------------------------------------------------*/

proc cas;

    /* Check existing session */
    session.sessionStatus;

    /* Check SALES source table */
    table.tableInfo /
        caslib="CASUSER(chinmay.rane241@vit.edu)",
        name="SALES";

quit;



/*--------------------------------------------------------------
  STEP 2: CREATE MODELLING DATA WORKSPACE
--------------------------------------------------------------*/

proc cas;

    table.copyTable /
        table={
            caslib="CASUSER(chinmay.rane241@vit.edu)",
            name="SALES"
        },
        casout={
            caslib="CASUSER(chinmay.rane241@vit.edu)",
            name="MARKETIQ_MODEL_DATA",
            replace=TRUE
        };

    /* Verify copied dataset */
    table.tableInfo /
        caslib="CASUSER(chinmay.rane241@vit.edu)",
        name="MARKETIQ_MODEL_DATA";

quit;


/*==============================================================
  STEP 3: CLEAN AND PREPARE MODELLING DATA
==============================================================*/

proc cas;

    table.copyTable /
        table={
            caslib="CASUSER(chinmay.rane241@vit.edu)",
            name="MARKETIQ_MODEL_DATA",

            /* Keep only required columns */
            vars={
                {name="ID"},
                {name="PRODUCT NUMBER"},
                {name="PRODUCT CODE"},
                {name="PRODUCT CODE TYPE"},
                {name="TOTAL SALES"}
            },

            /* Remove incomplete and invalid observations */
            where="
                ID IS NOT MISSING AND
                PRODUCT NUMBER IS NOT MISSING AND
                PRODUCT CODE IS NOT MISSING AND
                PRODUCT CODE TYPE IN ('A','I','U','Y') AND
                TOTAL SALES IS NOT MISSING
            ",

            /* Create clean variable names */
            computedVars={
                {name="PRODUCT_NUMBER"},
                {name="PRODUCT_CODE"},
                {name="PRODUCT_TYPE"},
                {name="TARGET_SALES"}
            },

            computedVarsProgram="
                PRODUCT_NUMBER = 'PRODUCT NUMBER'n;
                PRODUCT_CODE = 'PRODUCT CODE'n;
                PRODUCT_TYPE = 'PRODUCT CODE TYPE'n;
                TARGET_SALES = 'TOTAL SALES'n;
            "
        },

        casout={
            caslib="CASUSER(chinmay.rane241@vit.edu)",
            name="MARKETIQ_MODEL_CLEAN",
            replace=TRUE
        };

    /* Verify output */
    table.tableInfo /
        caslib="CASUSER(chinmay.rane241@vit.edu)",
        name="MARKETIQ_MODEL_CLEAN";

    table.columnInfo /
        table={
            caslib="CASUSER(chinmay.rane241@vit.edu)",
            name="MARKETIQ_MODEL_CLEAN"
        };

quit;

