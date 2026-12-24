// CanaryLoop — Project 1 pipeline: commit → test → scan → Selenium gate → GitOps promotion.
// Blueprint steps 1–4. CI never runs `kubectl apply`: it only bumps the image tag in the
// GitOps config, and ArgoCD reconciles the cluster (step 5).
//
// Required Jenkins credentials (configure once, never hardcode):
//   registry-creds   username/password for the container registry
//   gitops-ssh-key   SSH key with push access to the GitOps config repo
// Pipeline params:
//   DEPLOY_VM        'true'  → also run the Ansible rolling VM deploy at the end
//   GITOPS_REPO_URL  git remote of the GitOps config repo (defaults to this repo's k8s overlays)
//   GITOPS_BRANCH    target branch in the GitOps repo (default: main)

pipeline {
    agent any

    options {
        timestamps()
        disableConcurrentBuilds()
        timeout(time: 30, unit: 'MINUTES')
        buildDiscarder(logRotator(numToKeepStr: '20'))
    }

    parameters {
        booleanParam(name: 'DEPLOY_VM', defaultValue: false, description: 'Also run Ansible rolling deploy to VM targets after promotion')
        string(name: 'GITOPS_REPO_URL', defaultValue: '', description: 'GitOps repo URL (blank = use this repo)')
        string(name: 'GITOPS_BRANCH', defaultValue: 'main', description: 'GitOps target branch')
        string(name: 'REGISTRY', defaultValue: 'ghcr.io', description: 'Container registry host')
        string(name: 'IMAGE_REPO', defaultValue: 'canaryloop/canaryloop', description: 'Image repository path')
    }

    environment {
        IMAGE_TAG  = "${params.REGISTRY}/${params.IMAGE_REPO}:${env.GIT_COMMIT.take(12)}"
        STAGING_URL = 'http://127.0.0.1:5001'
    }

    stages {
        stage('Checkout') {
            steps {
                checkout scm
                script {
                    env.IMAGE_TAG = "${params.REGISTRY}/${params.IMAGE_REPO}:${env.GIT_COMMIT.take(12)}"
                }
                sh 'git log -1 --oneline'
            }
        }

        stage('Unit Tests') {
            steps {
                sh '''
                    python3 -m venv .venv-ci
                    . .venv-ci/bin/activate
                    pip install -q -r requirements-dev.txt
                    python -m pytest tests/unit -q --junitxml=reports/unit.xml
                '''
                junit allowEmptyResults: true, testResults: 'reports/unit.xml'
            }
        }

        stage('Build & Push Image') {
            steps {
                withCredentials([usernamePassword(credentialsId: 'registry-creds', usernameVariable: 'REG_USER', passwordVariable: 'REG_PASS')]) {
                    sh '''
                        echo "$REG_PASS" | docker login ${REGISTRY} -u "$REG_USER" --password-stdin
                        docker build -t ${IMAGE_TAG} .
                        docker push ${IMAGE_TAG}
                        # Pin the digest — promotion below uses digest, not the mutable tag.
                        docker inspect --format='{{index .RepoDigests 0}}' ${IMAGE_TAG} > image-digest.txt
                    '''
                }
                archiveArtifacts artifacts: 'image-digest.txt', allowEmptyArchive: true
            }
        }

        stage('Scan Image (Trivy)') {
            steps {
                // Fails the build on CRITICAL/HIGH CVEs or leaked secrets (trivy.yaml).
                sh 'trivy image --config trivy.yaml --exit-code 1 ${IMAGE_TAG}'
            }
        }

        stage('Selenium Gate') {
            steps {
                // Ephemeral staging service from the just-built image; failed assertions
                // block promotion immediately (blueprint step 3).
                sh '''
                    docker run -d --name canaryloop-staging-ci -p 5001:5000 \
                        -e CANARYLOOP_COMMIT=${GIT_COMMIT} ${IMAGE_TAG}
                    for i in $(seq 1 30); do
                        curl -fs ${STAGING_URL}/healthz && break || sleep 2
                    done
                    . .venv-ci/bin/activate
                    CANARYLOOP_BASE_URL=${STAGING_URL} python -m pytest tests/selenium -q \
                        --junitxml=reports/selenium.xml || true
                '''
                junit allowEmptyResults: true, testResults: 'reports/selenium.xml'
                script {
                    // Re-check the report: a red Selenium suite must stop the pipeline.
                    def report = readFile('reports/selenium.xml')
                    if (report.contains('failures="0"') == false || report.contains('errors="0"') == false) {
                        error('Selenium gate failed — promotion blocked')
                    }
                }
            }
            post {
                always {
                    sh 'docker logs canaryloop-staging-ci > staging.log 2>&1 || true'
                    sh 'docker rm -f canaryloop-staging-ci || true'
                    archiveArtifacts artifacts: 'reports/selenium.xml, staging.log', allowEmptyArchive: true
                }
            }
        }

        stage('Promote via GitOps') {
            steps {
                // Update ONLY the image tag in GitOps config. ArgoCD does the rest;
                // Argo Rollouts runs the progressive canary + analysis gate.
                withCredentials([sshUserPrivateKey(credentialsId: 'gitops-ssh-key', keyFileVariable: 'KEY')]) {
                    sh '''
                        export GIT_SSH_COMMAND="ssh -i $KEY -o StrictHostKeyChecking=no"
                        DIGEST_REF=$(tr -d '\\n' < image-digest.txt)
                        if [ -n "${GITOPS_REPO_URL}" ]; then
                            rm -rf gitops-work && git clone -b ${GITOPS_BRANCH} ${GITOPS_REPO_URL} gitops-work
                            WORKDIR=gitops-work
                        else
                            WORKDIR=.
                        fi
                        scripts/bump-image.sh "$WORKDIR" "${DIGEST_REF}"
                        cd "$WORKDIR"
                        git config user.name "canaryloop-ci"
                        git config user.email "canaryloop-ci@users.noreply.github.com"
                        git add k8s/
                        if git diff --cached --quiet; then
                            echo "No image change to promote"
                        else
                            git commit -m "chore(gitops): promote ${DIGEST_REF}"
                            git push origin ${GITOPS_BRANCH}
                        fi
                    '''
                }
                sh 'scripts/release-ledger.sh promoted ${IMAGE_TAG} ${GIT_COMMIT}'
            }
        }

        stage('Deploy to VMs (Ansible)') {
            when { expression { params.DEPLOY_VM } }
            steps {
                // Hybrid target (blueprint step 4a): rolling Ansible deploy to legacy/VM fleet.
                sh '''
                    . .venv-ci/bin/activate
                    pip install -q ansible
                    ansible-playbook ansible/deploy-vm.yml \
                        -e image_ref=${IMAGE_TAG} \
                        -e commit=${GIT_COMMIT}
                '''
            }
        }
    }

    post {
        failure {
            sh 'scripts/release-ledger.sh failed ${IMAGE_TAG} ${GIT_COMMIT} || true'
        }
        cleanup {
            sh 'docker logout ${REGISTRY} || true'
        }
    }
}
